# Outreach Agent UI - Deployment Guide

## Local Development

### Prerequisites
- Python 3.9+
- pip package manager
- `.env` file with `ANTHROPIC_API_KEY`

### Quick Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env file
cat > .env << EOF
ANTHROPIC_API_KEY=sk-your-key-here
EOF

# 3. Run the application
./start.sh
# or
python3 app.py
```

The UI will be available at `http://localhost:5000`

---

## Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# 1. Ensure .env file exists with your API key
cat > .env << EOF
ANTHROPIC_API_KEY=sk-your-key-here
EOF

# 2. Start with Docker Compose
docker-compose up -d

# 3. View logs
docker-compose logs -f outreach-ui

# 4. Stop
docker-compose down
```

The UI will be available at `http://localhost:5000`

### Option 2: Manual Docker

```bash
# Build image
docker build -t outreach-agent:latest .

# Run container
docker run -d \
  --name outreach-agent \
  -p 5000:5000 \
  -e ANTHROPIC_API_KEY=sk-your-key-here \
  -v $(pwd)/outreach.db:/app/outreach.db \
  -v $(pwd)/uploads:/app/uploads \
  outreach-agent:latest

# View logs
docker logs -f outreach-agent

# Stop container
docker stop outreach-agent
docker rm outreach-agent
```

---

## Production Deployment

### Using Gunicorn (Recommended for Production)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables

Set these in production:

```bash
ANTHROPIC_API_KEY=sk-your-key-here
FLASK_ENV=production
FLASK_DEBUG=0
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Using Systemd Service (Linux)

Create `/etc/systemd/system/outreach-agent.service`:

```ini
[Unit]
Description=Outreach Agent UI
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/outreach_agent
Environment="ANTHROPIC_API_KEY=sk-your-key-here"
ExecStart=/usr/bin/python3 -m gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable outreach-agent
sudo systemctl start outreach-agent
sudo systemctl status outreach-agent
```

---

## Cloud Deployment

### Heroku

```bash
# Install Heroku CLI
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variable
heroku config:set ANTHROPIC_API_KEY=sk-your-key-here

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

Create `Procfile`:
```
web: gunicorn app:app
```

### AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.9 outreach-agent

# Create environment
eb create outreach-env

# Set environment variable
eb setenv ANTHROPIC_API_KEY=sk-your-key-here

# Deploy
eb deploy

# View status
eb status
eb logs
```

### Google Cloud Run

```bash
# Build and push image
gcloud builds submit --tag gcr.io/PROJECT-ID/outreach-agent

# Deploy
gcloud run deploy outreach-agent \
  --image gcr.io/PROJECT-ID/outreach-agent \
  --platform managed \
  --region us-central1 \
  --set-env-vars ANTHROPIC_API_KEY=sk-your-key-here \
  --allow-unauthenticated
```

---

## Database Management

### Backup Database

```bash
# Local backup
cp outreach.db outreach.db.backup.$(date +%Y%m%d_%H%M%S)

# Docker backup
docker-compose exec outreach-ui cp outreach.db outreach.db.backup
docker-compose cp outreach-ui:/app/outreach.db ./backup/
```

### Reset Database

```bash
# Remove database (starts fresh)
rm outreach.db

# Or from Docker
docker-compose exec outreach-ui rm outreach.db
```

---

## Monitoring

### Health Check

```bash
# Check if app is running
curl http://localhost:5000/api/stats
```

### Logs

```bash
# Local
tail -f *.log

# Docker
docker-compose logs -f outreach-ui

# Heroku
heroku logs --tail

# Systemd
sudo journalctl -u outreach-agent -f
```

---

## Scaling

### Horizontal Scaling with Docker Compose

```yaml
version: '3.8'

services:
  outreach-ui:
    build: .
    ports:
      - "5000-5003:5000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    depends_on:
      - nginx
      
  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - outreach-ui
```

### Load Balancing

For production, use:
- **AWS**: Load Balancer + Auto Scaling
- **Google Cloud**: Load Balancer + Instance Groups
- **Heroku**: Automatic load balancing
- **Self-hosted**: Nginx or HAProxy

---

## Performance Optimization

### Database
- Regular backups
- Monitor database size
- Archive old sequences after 90 days

### Caching
- Enable browser caching in Nginx
- Use Redis for API caching (future enhancement)

### CDN
- Serve static assets from CDN (future)
- CloudFlare or AWS CloudFront

### API
- Add rate limiting
- Implement request queuing for generation jobs
- Use Celery for async sequence generation

---

## Security Checklist

- [ ] HTTPS/SSL enabled
- [ ] API key stored securely (environment variables)
- [ ] CORS properly configured
- [ ] Rate limiting implemented
- [ ] Database password protection
- [ ] Regular backups
- [ ] Firewall rules configured
- [ ] Monitor for suspicious activity

---

## Troubleshooting

### Port Already in Use
```bash
# Find and kill process
lsof -ti:5000 | xargs kill -9
```

### Database Locked
```bash
# Reset database
rm outreach.db
# App will create new one on start
```

### Memory Issues
```bash
# Monitor usage
docker stats

# Limit memory in docker-compose.yml
services:
  outreach-ui:
    mem_limit: 512m
    memswap_limit: 1g
```

### API Rate Limiting
- Implement exponential backoff in frontend
- Add queue for sequence generation
- Cache responses where possible

---

## Maintenance

### Weekly
- Check logs for errors
- Verify backups

### Monthly
- Review API usage
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Monitor database size

### Quarterly
- Security audit
- Performance review
- Cost optimization

---

## Support

For issues:
1. Check logs
2. Verify API key is valid
3. Ensure database is accessible
4. Check network connectivity
5. Review error messages in UI

See `README_UI.md` for detailed documentation.
