from flask import Flask, request, jsonify, send_from_directory
import os
import uuid

app = Flask(__name__)

# 配置上传文件夹
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 确保上传文件夹存在
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 检查文件扩展名是否允许
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 文件上传API
@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': '没有文件部分'}), 400
    
    files = request.files.getlist('file')
    uploaded_files = []
    
    for file in files:
        if file.filename == '':
            continue
        if file and allowed_file(file.filename):
            # 生成唯一文件名
            filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            uploaded_files.append({
                'filename': filename,
                'original_name': file.filename
            })
    
    return jsonify({'files': uploaded_files}), 200

# 获取所有上传图片API
@app.route('/api/images', methods=['GET'])
def get_images():
    try:
        # 获取上传文件夹中的所有文件
        files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) 
                 if allowed_file(f) and os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]
        
        # 构建图片URL列表
        images = [{"filename": f, "url": f"/uploads/{f}"} for f in files]
        
        return jsonify({'images': images}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 提供uploads文件夹的静态文件服务
@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# 提供根目录的静态文件服务
@app.route('/<path:path>')
def static_file(path):
    return send_from_directory('.', path)

# 提供根路径的默认页面
@app.route('/')
def index():
    return send_from_directory('.', '粒子圣诞树.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
