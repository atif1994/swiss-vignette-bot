# Swiss Vignette Buying Bot

A fully automated web application for purchasing Swiss vignettes from the official admin.ch website. The application provides a user-friendly web interface and handles the complete automation process including form filling, payment URL generation, and Firebase integration.

## 🚀 Features

- **Web Interface**: Clean, modern Flask-based web application
- **Real Automation**: Automated form filling on official Swiss government website
- **Firebase Integration**: Secure data storage and order management
- **Payment URL Generation**: Generates working payment URLs for checkout
- **Multi-Country Support**: Switzerland and Bulgaria support
- **Error Handling**: Robust error handling and user feedback

## 📁 Project Structure

```
highway-vignette-tool/
├── improved_frontend_website.py    # Main Flask web application
├── models.py                       # Data models and enums
├── enhanced_firebase_integration.py # Firebase integration
├── real_automation_bot.py         # Core automation bot
├── working_swiss_bot.py           # Working bot implementation
├── firebase-service-account.json  # Firebase credentials
├── requirements.txt               # Python dependencies
├── venv/                          # Virtual environment
└── README.md                      # This file
```

## 🛠️ Installation

1. **Clone or download the project**
2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

4. **Set up Firebase**:
   - Place your Firebase service account JSON file as `firebase-service-account.json`
   - Ensure Firebase project is configured for Firestore

## 🚀 Usage

### Start the Application

```bash
python improved_frontend_website.py
```

The application will start on `http://localhost:5001`

### Web Interface

1. **Open your browser** and go to `http://localhost:5001`
2. **Fill out the form**:
   - Vehicle Number Plate (e.g., AB123CD)
   - Country (Switzerland or Bulgaria)
   - Vehicle Type (Car, Motorcycle, Truck, Bus)
   - Customer Email (Optional)
3. **Click "Start Automation"**
4. **Wait for processing** - The bot will:
   - Open the official website
   - Fill out the form automatically
   - Generate a payment URL
   - Save the order to Firebase
5. **Complete payment** using the generated URL

## 🔧 Technical Details

### Core Components

- **Flask Web App**: Serves the user interface and handles API requests
- **Playwright Automation**: Handles browser automation and form filling
- **Firebase Integration**: Stores order data and payment URLs
- **Real Website Interaction**: Works with official Swiss government website

### Data Flow

1. User submits form → Flask receives data
2. Flask calls automation bot → Bot opens official website
3. Bot fills form → Generates payment URL
4. Bot saves to Firebase → Returns success response
5. User receives payment URL → Completes payment

### Error Handling

- Form validation on frontend
- Network timeout handling
- Firebase connection errors
- Website navigation failures
- Payment URL generation errors

## 📊 Firebase Integration

The application stores:
- Order details (vehicle plate, country, type)
- Customer information
- Payment URLs
- Order status and timestamps
- Analytics data

## 🔒 Security

- Firebase authentication
- Secure credential storage
- Input validation
- Error logging
- No sensitive data exposure

## 🐛 Troubleshooting

### Common Issues

1. **Email field goes blank**: Check browser console for JavaScript errors
2. **Firebase connection fails**: Verify `firebase-service-account.json` file
3. **Automation fails**: Check if official website is accessible
4. **Payment URL not working**: Verify URL format and domain

### Debug Mode

The application includes extensive logging:
- Console logs in browser (F12 → Console)
- Server logs in terminal
- Firebase operation logs
- Automation step logs

## 📝 Requirements

- Python 3.8+
- Playwright browser automation
- Firebase project with Firestore
- Internet connection for website access

## 🎯 Supported Countries

- **Switzerland**: Full automation support
- **Bulgaria**: Basic support (may have anti-bot protection)

## 📞 Support

For issues or questions:
1. Check the browser console for errors
2. Verify Firebase credentials
3. Ensure all dependencies are installed
4. Check network connectivity

---

**Note**: This application automates the official Swiss government website. Ensure you have permission to use automated tools and follow all terms of service.