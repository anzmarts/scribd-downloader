"""
Scribd Downloader - Web Application
Flask web app để tải và chuyển đổi Scribd documents thành PDF
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import base64
import tempfile
from datetime import datetime
from scribd_processor import ScribdProcessor

app = Flask(__name__)
CORS(app)

# Cấu hình
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# Khởi tạo processor
processor = ScribdProcessor()


@app.route('/')
def index():
    """Trang chủ"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Scribd Downloader API is running',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/download', methods=['POST'])
def download_pdf():
    """API endpoint để tải và chuyển đổi Scribd document thành PDF"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL không được để trống'
            }), 400
        
        url = data['url'].strip()
        
        if not url:
            return jsonify({
                'success': False,
                'error': 'URL không hợp lệ'
            }), 400
        
        # Xử lý download
        result = processor.process_scribd_url(url)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Có lỗi xảy ra khi xử lý')
            }), 500
        
        # Trả về PDF dưới dạng base64
        return jsonify({
            'success': True,
            'pdf_data': result['pdf_data'],
            'filename': result['filename'],
            'size': result['size'],
            'message': 'Tải PDF thành công'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Lỗi server: {str(e)}'
        }), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Lấy trạng thái của processor"""
    return jsonify({
        'status': processor.get_status(),
        'timestamp': datetime.now().isoformat()
    })


if __name__ == '__main__':
    # Chạy app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    app.run(host='0.0.0.0', port=port, debug=debug)

