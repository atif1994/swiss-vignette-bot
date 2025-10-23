# 🚀 Swiss Vignette Bot - Deployment Guide

This guide will help you deploy your Swiss Vignette Bot to a live server so others can access it instead of just localhost.

## 📋 Prerequisites

- Python 3.8+ installed
- Git installed
- Your project files ready
- Firebase credentials (optional)

## 🌐 Deployment Options

### Option 1: Railway (Recommended - Free & Easy)

Railway is the easiest way to deploy your Flask app with zero configuration.

#### Steps:

1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Deploy Your App**
   ```bash
   # Install Railway CLI
   npm install -g @railway/cli
   
   # Login to Railway
   railway login
   
   # Deploy your project
   railway deploy
   ```

3. **Set Environment Variables** (in Railway dashboard)
   - `FLASK_ENV=production`
   - `FIREBASE_DEMO_MODE=True`

4. **Your app will be live at**: `https://your-app-name.railway.app`

### Option 2: Heroku (Popular Platform)

#### Steps:

1. **Install Heroku CLI**
   ```bash
   # On macOS
   brew install heroku/brew/heroku
   
   # Or download from heroku.com
   ```

2. **Login and Create App**
   ```bash
   heroku login
   heroku create your-swiss-vignette-bot
   ```

3. **Deploy**
   ```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

4. **Set Environment Variables**
   ```bash
   heroku config:set FLASK_ENV=production
   heroku config:set FIREBASE_DEMO_MODE=True
   ```

5. **Open Your App**
   ```bash
   heroku open
   ```

### Option 3: VPS/Cloud Server (Advanced)

For full control, deploy to a VPS like DigitalOcean, AWS, or Google Cloud.

#### Steps:

1. **Set up Ubuntu Server**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install python3 python3-pip python3-venv nginx -y
   ```

2. **Deploy Your App**
   ```bash
   # Clone your repository
   git clone <your-repo-url>
   cd highway-vignette-tool
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   playwright install
   ```

3. **Configure Nginx** (create `/etc/nginx/sites-available/vignette-bot`)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:5001;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

4. **Set up Systemd Service** (create `/etc/systemd/system/vignette-bot.service`)
   ```ini
   [Unit]
   Description=Swiss Vignette Bot
   After=network.target
   
   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/highway-vignette-tool
   Environment=PATH=/home/ubuntu/highway-vignette-tool/venv/bin
   ExecStart=/home/ubuntu/highway-vignette-tool/venv/bin/python app.py
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```

5. **Start Services**
   ```bash
   sudo systemctl enable vignette-bot
   sudo systemctl start vignette-bot
   sudo systemctl enable nginx
   sudo systemctl start nginx
   ```

## 🔧 Production Configuration

### Update Your Flask App

Your `improved_frontend_website.py` needs these changes for production:

```python
# At the bottom of the file, change:
if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=False)
```

### Environment Variables

Create a `.env` file (copy from `env_example.txt`):

```bash
# Copy the example file
cp env_example.txt .env

# Edit with your values
nano .env
```

### Firebase Configuration

1. **For Production**: Upload your `firebase-service-account.json`
2. **For Demo**: Set `FIREBASE_DEMO_MODE=True`

## 🚀 Quick Deploy Commands

### Railway (Fastest)
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway deploy
```

### Heroku
```bash
# Create Heroku app
heroku create your-app-name

# Deploy
git push heroku main

# Open in browser
heroku open
```

## 🔍 Testing Your Deployment

1. **Check if your app is running**
   - Visit your live URL
   - Fill out the form
   - Test the automation

2. **Monitor logs**
   ```bash
   # Railway
   railway logs
   
   # Heroku
   heroku logs --tail
   ```

## 🛠️ Troubleshooting

### Common Issues:

1. **Port binding errors**
   - Make sure you're using `host='0.0.0.0'`
   - Check the PORT environment variable

2. **Playwright issues**
   - Run `playwright install` on your server
   - Some platforms may need additional dependencies

3. **Firebase connection**
   - Check your service account file
   - Enable demo mode if needed

4. **Static files not loading**
   - Check your HTML template paths
   - Ensure all assets are included

## 📊 Monitoring

### Railway
- Built-in monitoring dashboard
- Automatic scaling
- Easy environment variable management

### Heroku
```bash
# Check app status
heroku ps

# View logs
heroku logs --tail

# Scale if needed
heroku ps:scale web=1
```

## 🔒 Security Considerations

1. **Environment Variables**
   - Never commit `.env` files
   - Use platform-specific secret management

2. **Firebase Security**
   - Restrict Firebase rules
   - Use service account with minimal permissions

3. **HTTPS**
   - Most platforms provide HTTPS automatically
   - For VPS, set up SSL certificates

## 📈 Scaling

### Railway/Heroku
- Automatic scaling based on traffic
- Easy to upgrade plans

### VPS
- Manual scaling
- Use load balancers for high traffic
- Consider Docker for easier management

## 🎯 Next Steps

1. **Choose your deployment method**
2. **Follow the specific steps above**
3. **Test your live application**
4. **Share the URL with users**
5. **Monitor and maintain**

## 📞 Support

If you encounter issues:
1. Check the logs first
2. Verify environment variables
3. Test locally before deploying
4. Check platform-specific documentation

---

**Your Swiss Vignette Bot will be live and accessible to users worldwide!** 🌍
