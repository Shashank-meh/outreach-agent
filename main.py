import csv
import json
import sys
from pathlib import Path

import click
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from copywriter import generate_sequence
from enrichment import enrich_from_csv_row, enrich_lead
from models import Sequence, Tier
from personas import classify_persona
from signals import score_signals
from storage import (
    get_all_leads,
    get_sequences_for_lead,
    init_db,
    save_lead,
    save_sequence,
)

load_dotenv()
console = Console()


@click.group()
def cli():
    """Outreach Agent — signal-first B2B outreach automation"""
    init_db()


# ── Commands ──────────────────────────────────────────────────────────────────

@cli.command("add-leads")
@click.argument("csv_file", type=click.Path(exists=True))
def add_leads(csv_file):
    """Import and score leads from a CSV file."""
    with open(csv_file, newline="") as f:
        leads = [enrich_from_csv_row(row) for row in csv.DictReader(f)]

    console.print(f"\n[bold]Importing {len(leads)} leads...[/bold]\n")

    hot, warm, cold = 0, 0, 0
    for lead in leads:
        lead = enrich_lead(lead)
        lead.persona = classify_persona(lead)
        lead.signal_score, lead.tier = score_signals(lead.signals)
        lead.id = save_lead(lead)

        tier_color = {"hot": "red", "warm": "yellow", "cold": "blue"}[lead.tier.value]
        signal_summary = lead.signals[0].description[:55] if lead.signals else "no signals"

        console.print(
            f"  [{tier_color}]{lead.tier.value.upper():4}[/{tier_color}]  "
            f"[bold]{lead.first_name} {lead.last_name}[/bold]  "
            f"[dim]{lead.title} @ {lead.company.name}[/dim]\n"
            f"       persona=[cyan]{lead.persona.value}[/cyan]  "
            f"score=[yellow]{lead.signal_score}[/yellow]  "
            f"signal=[dim]{signal_summary}[/dim]"
        )

        if lead.tier == Tier.HOT:
            hot += 1
        elif lead.tier == Tier.WARM:
            warm += 1
        else:
            cold += 1

    console.print(
        f"\n[green]✓ Imported {len(leads)} leads[/green]  "
        f"[red]■ Hot: {hot}[/red]  [yellow]■ Warm: {warm}[/yellow]  [blue]■ Cold: {cold}[/blue]"
        f"\n\nNext: [bold]python main.py generate --tier hot[/bold]"
    )


@cli.command()
@click.option("--tier", type=click.Choice(["hot", "warm", "cold", "all"]), default="hot")
@click.option("--limit", default=10, help="Max leads to process")
def generate(tier, limit):
    """Generate Claude-written sequences for scored leads."""
    leads = get_all_leads()

    if tier != "all":
        leads = [l for l in leads if l.tier.value == tier]
    leads = leads[:limit]

    if not leads:
        console.print(f"[yellow]No {tier} leads found. Run 'add-leads' first.[/yellow]")
        return

    console.print(f"\n[bold]Generating sequences for {len(leads)} {tier} leads...[/bold]\n")
    errors = []

    for i, lead in enumerate(leads, 1):
        label = f"[{i}/{len(leads)}] {lead.first_name} {lead.last_name} ({lead.persona.value})"
        try:
            with console.status(f"{label}..."):
                messages = generate_sequence(lead)

            save_sequence(Sequence(
                lead_id=lead.id,
                tier=lead.tier,
                persona=lead.persona,
                messages=messages,
                status="ready",
            ))
            console.print(f"  [green]✓[/green] {label} — {len(messages)} messages")

            # Show cache stats if available (useful for cost monitoring)
        except Exception as e:
            errors.append((lead, str(e)))
            console.print(f"  [red]✗[/red] {label} — {e}")

    if errors:
        console.print(f"\n[yellow]⚠ {len(errors)} failures. Re-run to retry.[/yellow]")
    else:
        console.print(
            f"\n[green]✓ {len(leads)} sequences ready.[/green]  "
            f"Next: [bold]python main.py show[/bold]  |  "
            f"[bold]python main.py preview <id>[/bold]"
        )


@cli.command()
@click.option("--tier", type=click.Choice(["hot", "warm", "cold", "all"]), default="all")
def show(tier):
    """Show the scored pipeline."""
    all_leads = get_all_leads()
    display_leads = [l for l in all_leads if tier == "all" or l.tier.value == tier]

    if not display_leads:
        console.print("[yellow]No leads found. Run 'add-leads' first.[/yellow]")
        return

    table = Table(
        title=f"Outreach Pipeline — {tier.upper()}",
        show_header=True,
        header_style="bold",
        border_style="dim",
    )
    table.add_column("#", width=4, justify="right")
    table.add_column("Tier", width=5)
    table.add_column("Name", width=20)
    table.add_column("Title", width=26)
    table.add_column("Company", width=20)
    table.add_column("Persona", width=17)
    table.add_column("Top Signal", width=40)
    table.add_column("Score", width=6, justify="right")

    tier_colors = {"hot": "red", "warm": "yellow", "cold": "blue"}

    for lead in display_leads:
        c = tier_colors[lead.tier.value]
        top_signal = lead.signals[0].description if lead.signals else "—"
        if len(top_signal) > 38:
            top_signal = top_signal[:35] + "..."

        table.add_row(
            str(lead.id),
            f"[{c}]{lead.tier.value.upper()}[/{c}]",
            f"{lead.first_name} {lead.last_name}",
            lead.title[:25],
            lead.company.name[:19],
            lead.persona.value,
            top_signal,
            f"[bold]{lead.signal_score}[/bold]",
        )

    console.print(table)

    hot = sum(1 for l in all_leads if l.tier == Tier.HOT)
    warm = sum(1 for l in all_leads if l.tier == Tier.WARM)
    cold = sum(1 for l in all_leads if l.tier == Tier.COLD)
    console.print(
        f"\nTotal pipeline: [red]■ Hot {hot}[/red]  "
        f"[yellow]■ Warm {warm}[/yellow]  [blue]■ Cold {cold}[/blue]"
    )


@cli.command()
@click.argument("lead_id", type=int)
def preview(lead_id):
    """Preview the generated sequence for a specific lead."""
    leads = get_all_leads()
    lead = next((l for l in leads if l.id == lead_id), None)

    if not lead:
        console.print(f"[red]Lead {lead_id} not found.[/red]")
        sys.exit(1)

    sequences = get_sequences_for_lead(lead_id)

    tier_colors = {"hot": "red", "warm": "yellow", "cold": "blue"}
    tc = tier_colors[lead.tier.value]

    console.print(Panel(
        f"[bold]{lead.first_name} {lead.last_name}[/bold]  ·  {lead.title} @ [cyan]{lead.company.name}[/cyan]\n"
        f"Tier: [{tc}]{lead.tier.value.upper()}[/{tc}]  "
        f"Persona: [bold]{lead.persona.value}[/bold]  "
        f"Score: [yellow]{lead.signal_score}[/yellow]\n"
        f"Signals: {' | '.join(s.description for s in lead.signals) or 'None'}",
        title=f"Lead #{lead_id}",
        border_style="green",
    ))

    if not sequences:
        console.print("[yellow]No sequence yet. Run 'generate' first.[/yellow]")
        return

    step_colors = {1: "green", 2: "yellow", 3: "red"}
    step_icons = {1: "📧", 2: "💼", 3: "📧"}

    for msg in sequences[0].messages:
        header = f"{step_icons[msg.step]} Step {msg.step} · {msg.channel.upper()}"
        if msg.subject:
            header += f"  —  Subject: \"{msg.subject}\""

        console.print(Panel(
            msg.body,
            title=header,
            border_style=step_colors.get(msg.step, "white"),
            padding=(1, 2),
        ))


@cli.command()
@click.option("--format", "fmt", type=click.Choice(["json", "csv", "txt"]), default="json")
@click.option("--output", "-o", default="sequences_export", help="Output filename (no extension)")
@click.option("--tier", type=click.Choice(["hot", "warm", "cold", "all"]), default="all")
def export(fmt, output, tier):
    """Export ready-to-send sequences for upload to your sequencer."""
    leads = get_all_leads()
    if tier != "all":
        leads = [l for l in leads if l.tier.value == tier]

    rows = []
    for lead in leads:
        sequences = get_sequences_for_lead(lead.id)
        if not sequences:
            continue
        for msg in sequences[0].messages:
            rows.append({
                "lead_id": lead.id,
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "email": lead.email or "",
                "linkedin_url": lead.linkedin_url or "",
                "title": lead.title,
                "company": lead.company.name,
                "tier": lead.tier.value,
                "persona": lead.persona.value,
                "signal_score": lead.signal_score,
                "top_signal": lead.signals[0].description if lead.signals else "",
                "step": msg.step,
                "channel": msg.channel,
                "subject": msg.subject or "",
                "body": msg.body,
            })

    if not rows:
        console.print("[yellow]No sequences to export. Run 'generate' first.[/yellow]")
        return

    path = Path(output)

    if fmt == "json":
        out = path.with_suffix(".json")
        out.write_text(json.dumps(rows, indent=2))
    elif fmt == "csv":
        import csv as csv_mod
        out = path.with_suffix(".csv")
        with open(out, "w", newline="") as f:
            writer = csv_mod.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    else:
        out = path.with_suffix(".txt")
        lines = []
        for r in rows:
            lines += [
                "=" * 64,
                f"LEAD #{r['lead_id']}  {r['first_name']} {r['last_name']}  |  {r['title']} @ {r['company']}",
                f"Tier: {r['tier'].upper()}  Persona: {r['persona']}  Score: {r['signal_score']}",
                f"Signal: {r['top_signal']}",
                f"\nSTEP {r['step']} · {r['channel'].upper()}" + (f"\nSubject: {r['subject']}" if r["subject"] else ""),
                f"\n{r['body']}\n",
            ]
        out.write_text("\n".join(lines))

    console.print(f"[green]✓ Exported {len(rows)} messages → {out}[/green]")


if __name__ == "__main__":
    cli()
