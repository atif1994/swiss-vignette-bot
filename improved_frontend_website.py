#!/usr/bin/env python3
"""
Improved Frontend Website for Swiss Vignette Buying Bot
With Demo Mode and Better Error Handling
"""
from flask import Flask, render_template_string, request, jsonify
import json
from datetime import datetime
from enhanced_firebase_integration import setup_firebase
from models import VignetteOrder, Country, VignetteType, VehicleCategory, OrderStatus
import uuid

app = Flask(__name__)

# Initialize Firebase
firebase_manager = setup_firebase()

# HTML Template for the Frontend
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Swiss Vignette Buying Bot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .header h1 {
            color: #333;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            color: #666;
            font-size: 1.1em;
        }
        
        .demo-mode-toggle {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            text-align: center;
        }
        
        .demo-mode-toggle label {
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-weight: 600;
            color: #856404;
        }
        
        .demo-mode-toggle input[type="checkbox"] {
            margin-right: 10px;
            transform: scale(1.2);
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
            font-size: 1.1em;
        }
        
        input, select {
            width: 100%;
            padding: 15px;
            border: 2px solid #e1e5e9;
            border-radius: 10px;
            font-size: 1.1em;
            transition: border-color 0.3s ease;
        }
        
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .submit-btn {
            width: 100%;
            padding: 18px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1.2em;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s ease;
        }
        
        .submit-btn:hover {
            transform: translateY(-2px);
        }
        
        .submit-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .loading {
            display: none;
            text-align: center;
            margin-top: 20px;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 15px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .result {
            display: none;
            margin-top: 20px;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .result.success {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .result.error {
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        .result.demo {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
        }
        
        .payment-url {
            margin-top: 15px;
            padding: 15px;
            background: #e9ecef;
            border-radius: 8px;
            word-break: break-all;
        }
        
        .payment-url a {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }
        
        .payment-url a:hover {
            text-decoration: underline;
        }
        
        .status-log {
            display: none;
            margin-top: 20px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            max-height: 200px;
            overflow-y: auto;
        }
        
        .status-log h4 {
            margin-bottom: 10px;
            color: #333;
        }
        
        .status-log p {
            margin: 5px 0;
            font-size: 0.9em;
            color: #666;
        }
        
        .firebase-status {
            margin-top: 10px;
            padding: 10px;
            border-radius: 5px;
            font-size: 0.9em;
        }
        
        .firebase-status.connected {
            background: #d4edda;
            color: #155724;
        }
        
        .firebase-status.demo {
            background: #fff3cd;
            color: #856404;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🇨🇭 Swiss Vignette Bot</h1>
            <p>Automated Swiss Vignette Purchase System</p>
        </div>
        
        
        <form id="vignetteForm">
            <div class="form-group">
                <label for="vehiclePlate">Vehicle Number Plate</label>
                <input type="text" id="vehiclePlate" name="vehiclePlate" 
                       placeholder="e.g., AB123CD" required>
            </div>
            
            <div class="form-group">
                <label for="country">Country</label>
                <select id="country" name="country" required>
                    <option value="switzerland" selected>🇨🇭 Switzerland</option>
                    <option value="bulgaria">🇧🇬 Bulgaria</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="vehicleType">Vehicle Type</label>
                <select id="vehicleType" name="vehicleType" required>
                    <option value="car" selected>🚗 Car</option>
                    <option value="motorcycle">🏍️ Motorcycle</option>
                    <option value="truck">🚛 Truck</option>
                    <option value="bus">🚌 Bus</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="customerEmail">Customer Email (Optional)</label>
                <input type="email" id="customerEmail" name="customerEmail" 
                       placeholder="your@email.com">
            </div>
            
            <button type="button" class="submit-btn" id="myButton">
                🤖 Start Automation
            </button>
        </form>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>🤖 Bot is processing your order...</p>
            <p>This may take 1-2 minutes</p>
        </div>
        
        <div class="status-log" id="statusLog">
            <h4>📊 Automation Status</h4>
            <div id="statusContent"></div>
        </div>
        
        <div class="result" id="result">
            <div id="resultContent"></div>
        </div>
    </div>
    
    <script>
        // Wait for DOM to be ready
        document.addEventListener('DOMContentLoaded', function() {
            console.log('DOM loaded, setting up button listener...');
            
            const button = document.getElementById('myButton');
            console.log('Button element found:', button);
            
            if (!button) {
                console.error('Button not found!');
                alert('ERROR: Button not found!');
                return;
            }
            
            console.log('Button found successfully! Adding click listener...');
        
            button.addEventListener('click', async function(e) {
                e.preventDefault();
                console.log('Button clicked!');
                
                // Get form data
                const vehiclePlate = document.getElementById('vehiclePlate').value;
                const country = document.getElementById('country').value;
                const vehicleType = document.getElementById('vehicleType').value;
                const customerEmail = document.getElementById('customerEmail').value;
                
                console.log('Form data:', { vehiclePlate, country, vehicleType, customerEmail });
                
                // Show loading
                const loading = document.getElementById('loading');
                const result = document.getElementById('result');
                loading.style.display = 'block';
                result.style.display = 'none';
                
                try {
                    const response = await fetch('/process_order', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            vehiclePlate: vehiclePlate,
                            country: country,
                            vehicleType: vehicleType,
                            customerEmail: customerEmail
                        })
                    });
                    
                    const data = await response.json();
                    console.log('Response:', data);
                    
                    loading.style.display = 'none';
                    result.style.display = 'block';
                    
                    if (data.success) {
                        result.className = 'result success';
                        result.innerHTML = `
                            <h3>🎉 Automation Success!</h3>
                            <p>Your vignette order has been processed successfully.</p>
                            <p><strong>Order ID:</strong> ${data.order_id}</p>
                            <p><strong>Firebase ID:</strong> ${data.firebase_id}</p>
                            ${data.payment_url ? `
                                <div class="payment-url" style="margin: 15px 0; padding: 15px; background: #f0f8ff; border: 1px solid #007bff; border-radius: 8px;">
                                    <strong>💳 Your Personal Payment URL:</strong><br>
                                    <a href="${data.payment_url}" target="_blank" style="color: #007bff; text-decoration: underline; word-break: break-all; font-weight: bold;">${data.payment_url}</a>
                                    <div style="margin-top: 10px; font-size: 0.9em; color: #666;">
                                        <strong>🔒 Secure Swiss Government Portal</strong><br>
                                        <strong>🆔 Unique URL:</strong> This payment link is generated specifically for your order.<br>
                                        <strong>⏰ Valid for:</strong> 24 hours from generation time.
                                    </div>
                                </div>
                            ` : ''}
                            <p style="margin-top: 15px; font-size: 0.9em; color: #666;">
                                ${data.message}
                            </p>
                        `;
                    } else {
                        result.className = 'result error';
                        result.innerHTML = '<h3>❌ Error</h3><p>' + data.message + '</p>';
                    }
                    
                } catch (error) {
                    console.error('Error:', error);
                    loading.style.display = 'none';
                    result.style.display = 'block';
                    result.className = 'result error';
                    result.innerHTML = '<h3>❌ Connection Error</h3><p>Failed to connect to server.</p>';
                }
            });
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the main frontend page."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/process_order', methods=['POST'])
def process_order():
    """Process vignette order via automation bot."""
    try:
        # Get form data
        data = request.get_json()
        
        # Debug: Log received data
        print(f"Received form data: {data}")
        
        # Validate required fields
        if not data.get('vehiclePlate'):
            return jsonify({
                'success': False,
                'message': 'Vehicle plate is required',
                'error_details': {'field': 'vehiclePlate'}
            })
        
        # Always use real automation
        
        # Create order object using form data
        country = Country.SWITZERLAND if data.get('country') == 'switzerland' else Country.BULGARIA
        vehicle_category = VehicleCategory.CAR if data.get('vehicleType') == 'car' else VehicleCategory.MOTORCYCLE
        
        order = VignetteOrder(
            vehicle_plate=data['vehiclePlate'],
            country=country,
            start_date=datetime.now(),
            vignette_type=VignetteType.ANNUAL,
            vehicle_category=vehicle_category,
            customer_email=data.get('customerEmail', 'test@example.com')
        )
        
        # Always use REAL automation - no demo mode
        try:
            from real_automation_bot import RealSwissVignetteBot
            bot = RealSwissVignetteBot()
            result = bot.process_vignette_order(order)
            
            if result.success:
                # Store in Firebase
                firebase_id = firebase_manager.store_order(order, result)
                
                return jsonify({
                    'success': True,
                    'order_id': result.order_id,
                    'payment_url': result.payment_url,
                    'firebase_id': firebase_id,
                    'message': 'Real automation: Order processed successfully'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': f'Automation failed: {result.message}',
                    'error_details': result.error_details
                })
                    
        except Exception as automation_error:
            # Real automation failed - return error
            return jsonify({
                'success': False,
                'demo_mode': False,
                'message': f'Real automation failed: {str(automation_error)}',
                'error_details': {'error': str(automation_error)}
            })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}',
            'error_details': {'error': str(e)}
        })

if __name__ == '__main__':
    import os
    
    # Get port from environment variable (for deployment platforms)
    port = int(os.environ.get('PORT', 5001))
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print("🌐 Starting Swiss Vignette Buying Bot Frontend...")
    print(f"📝 Open your browser and go to: http://localhost:{port}")
    print("🤖 Real Automation: Full automation with Swiss government system")
    print("📊 Firebase: Real data storage")
    print(f"🔧 Debug Mode: {debug_mode}")
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
