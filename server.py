"""
Hugging Face API Proxy Server - Fixes CORS Issues
This server acts as a bridge between your browser and Hugging Face API

Installation:
pip install flask flask-cors requests

Usage:
1. Save this file as: server.py
2. Run: python server.py
3. Open the HTML file in your browser
4. The server will run on: http://localhost:5000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Store API token (you can also pass it from frontend)
HF_API_TOKEN = ""  # Leave empty to use token from frontend

@app.route('/')
def home():
    return """
    <html>
        <head>
            <title>Hugging Face Proxy Server</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                }
                .card {
                    background: white;
                    color: #333;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                }
                h1 { color: #667eea; }
                .status { 
                    display: inline-block;
                    background: #28a745; 
                    color: white; 
                    padding: 5px 15px; 
                    border-radius: 20px;
                    font-weight: bold;
                }
                code {
                    background: #f4f4f4;
                    padding: 2px 6px;
                    border-radius: 3px;
                    color: #e83e8c;
                }
                .info {
                    background: #d1ecf1;
                    border-left: 4px solid #0dcaf0;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                    color: #0c5460;
                }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>🚀 Hugging Face Proxy Server</h1>
                <p><span class="status">✓ RUNNING</span></p>
                
                <div class="info">
                    <h3>✅ Server is active and ready!</h3>
                    <p><strong>Server URL:</strong> <code>http://localhost:5000</code></p>
                    <p><strong>API Endpoint:</strong> <code>http://localhost:5000/api/chat</code></p>
                </div>
                
                <h3>📋 Next Steps:</h3>
                <ol>
                    <li>Keep this server running (don't close this terminal)</li>
                    <li>Open your <code>ai-chat.html</code> file in your browser</li>
                    <li>Enter your Hugging Face token</li>
                    <li>Start chatting - CORS issues are now fixed! 🎉</li>
                </ol>
                
                <h3>🛠️ Available Endpoints:</h3>
                <ul>
                    <li><code>GET /</code> - This status page</li>
                    <li><code>POST /api/chat</code> - Chat with AI models</li>
                    <li><code>POST /api/test</code> - Test connection</li>
                </ul>
                
                <p style="margin-top: 30px; color: #666; font-size: 14px;">
                    Press <strong>Ctrl+C</strong> in the terminal to stop the server
                </p>
            </div>
        </body>
    </html>
    """

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests from frontend"""
    try:
        data = request.json
        message = data.get('message')
        model = data.get('model', 'gpt2')
        token = data.get('token', HF_API_TOKEN)
        
        if not token:
            return jsonify({'error': 'No API token provided'}), 400
        
        # Make request to Hugging Face API (NEW ROUTER ENDPOINT)
        hf_url = "https://router.huggingface.co/v1/chat/completions"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': model,
            'messages': [
                {'role': 'user', 'content': message}
            ],
            'max_tokens': 200,
            'temperature': 0.8,
            'top_p': 0.95
        }
        
        response = requests.post(hf_url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            # Extract message from new format
            if 'choices' in result and len(result['choices']) > 0:
                ai_message = result['choices'][0]['message']['content']
                return jsonify({
                    'success': True,
                    'data': [{'generated_text': ai_message}]
                })
            else:
                return jsonify({
                    'success': True,
                    'data': result
                })
        else:
            return jsonify({
                'success': False,
                'error': response.text,
                'status_code': response.status_code
            }), response.status_code
            
    except requests.Timeout:
        return jsonify({
            'success': False,
            'error': 'Request timeout. Model might be loading. Try again in 20 seconds.'
        }), 504
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test', methods=['POST'])
def test_connection():
    """Test connection to Hugging Face API"""
    try:
        data = request.json
        token = data.get('token', HF_API_TOKEN)
        
        if not token:
            return jsonify({'error': 'No API token provided'}), 400
        
        # Test with the new API endpoint
        hf_url = "https://router.huggingface.co/v1/chat/completions"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'meta-llama/Llama-3.2-1B-Instruct',
            'messages': [{'role': 'user', 'content': 'Hello'}],
            'max_tokens': 10
        }
        
        response = requests.post(hf_url, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            return jsonify({
                'success': True,
                'message': 'Connection successful!'
            })
        else:
            return jsonify({
                'success': False,
                'error': response.text,
                'status_code': response.status_code
            }), response.status_code
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Server is running'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Hugging Face Proxy Server Starting...")
    print("="*60)
    print("\n✅ Server will run on: http://localhost:5000")
    print("📝 Open this URL in your browser to see status")
    print("\n🔧 Keep this terminal window open while using the chat app")
    print("🛑 Press Ctrl+C to stop the server\n")
    print("="*60 + "\n")
    
    # Run the server
    app.run(host='0.0.0.0', port=5000, debug=True)