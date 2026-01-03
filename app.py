from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
import paramiko
import os
from flask_sqlalchemy import SQLAlchemy
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/app/logs/app.log', encoding='utf-8') if os.path.exists('/app/logs') else logging.StreamHandler()
    ]
)

app = Flask(__name__)

# 数据库配置 - 自动检测运行环境
if os.path.exists('/app/app.py'):
    # Docker 环境
    db_path = '/app/instance/connections.db'
    os.makedirs('/app/instance', exist_ok=True)
    os.makedirs('/app/logs', exist_ok=True)
else:
    # 本地开发环境
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'instance', 'connections.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your_secret_key_change_this_in_production')
db = SQLAlchemy(app)

class SSHConnection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hostname = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    port = db.Column(db.Integer, default=22)
    router_type = db.Column(db.String(50), nullable=True)  # 新增路由器类型字段

with app.app_context():
    db.create_all()

def ssh_connect(hostname, username, password, port=22):
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname, port, username, password)
        return client
    except Exception as e:
        return str(e)

@app.route('/')
def index():
    connections = SSHConnection.query.all()
    return render_template('index.html', connections=connections)

@app.route('/add_connection', methods=['POST'])
def add_connection():
    hostname = request.form['hostname']
    username = request.form['username']
    password = request.form['password']
    port = request.form.get('port', 22, type=int)
    router_type = request.form.get('router_type', '')
    new_conn = SSHConnection(
        hostname=hostname, 
        username=username, 
        password=password, 
        port=port, 
        router_type=router_type
    )
    db.session.add(new_conn)
    db.session.commit()
    flash("连接已保存", "success")
    return redirect(url_for('index'))

@app.route('/update_hosts/<int:id>', methods=['POST'])
def update_hosts(id):
    conn = SSHConnection.query.get(id)
    if not conn:
        return jsonify({'error': '无效的连接'}), 400
    
    client = ssh_connect(conn.hostname, conn.username, conn.password, conn.port)
    if isinstance(client, str):
        return jsonify({'error': client}), 500
    
    new_entry = request.form['new_entry']
    if not new_entry.strip():
        return jsonify({'error': '输入不能为空'}), 400
    
    try:
        # 针对不同路由器类型特殊处理
        if conn.router_type == 'asus':
            # 对于华硕路由器，直接写入并重启DNS服务
            stdin, stdout, stderr = client.exec_command(f"echo '{new_entry}' >> /etc/hosts && killall -SIGHUP dnsmasq")
        else:
            # 对于其他路由器，尝试使用sudo或直接写入
            stdin, stdout, stderr = client.exec_command(f"echo '{new_entry}' >> /etc/hosts")
        
        output = stdout.read().decode()
        error = stderr.read().decode()
        client.close()
        
        if error and 'sudo' in error:
            # 如果不支持sudo，尝试直接写入
            stdin, stdout, stderr = client.exec_command(f"echo '{new_entry}' >> /etc/hosts")
            output = stdout.read().decode()
            error = stderr.read().decode()
        
        if error:
            return jsonify({'error': error}), 500
        return jsonify({'success': '主机文件更新成功！'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/view_hosts/<int:id>', methods=['GET'])
def view_hosts(id):
    conn = SSHConnection.query.get(id)
    if not conn:
        flash('无效的连接', 'error')
        return redirect(url_for('index'))

    try:
        client = ssh_connect(conn.hostname, conn.username, conn.password, conn.port)
        if isinstance(client, str):
            flash(f'连接失败: {client}', 'error')
            return redirect(url_for('index'))

        stdin, stdout, stderr = client.exec_command('cat /etc/hosts')
        hosts_content = stdout.read().decode('utf-8')
        client.close()

        # Calculate statistics
        import re
        lines = hosts_content.split('\n')
        total_lines = len(lines)
        valid_entries = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
        comment_lines = len([line for line in lines if line.strip().startswith('#')])
        file_size_kb = round(len(hosts_content) / 1024, 2)

        return render_template('hosts_view.html',
                             hosts_content=hosts_content,
                             connection_id=id,
                             total_lines=total_lines,
                             valid_entries=valid_entries,
                             comment_lines=comment_lines,
                             file_size_kb=file_size_kb)
    
    except Exception as e:
        flash(f'获取主机文件失败: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/update_hosts_file/<int:id>', methods=['POST'])
def update_hosts_file(id):
    conn = SSHConnection.query.get(id)
    if not conn:
        flash('无效的连接', 'error')
        return redirect(url_for('index'))
    
    hosts_content = request.form['hosts_content']
    
    try:
        # 创建新的连接，避免复用可能已失效的连接
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=conn.hostname, 
            port=conn.port, 
            username=conn.username, 
            password=conn.password,
            timeout=10  # 增加连接超时时间
        )
        
        try:
            # 使用 shell 命令写入文件，避免 SFTP 可能的问题
            # command = f"cat > /etc/hosts << EOL\n{hosts_content}\nEOL"
            # 使用 echo 命令写入文件，避免 EOL 问题
            command = f"echo '{hosts_content}' > /etc/hosts"

            stdin, stdout, stderr = client.exec_command(command, get_pty=True)
            
            # 读取命令执行结果
            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()
            
            if error:
                app.logger.error(f"写入文件时发生错误: {error}")
                flash(f'写入失败: {error}', 'error')
                return redirect(url_for('view_hosts', id=id))
            
            # 验证文件内容
            stdin, stdout, stderr = client.exec_command('cat /etc/hosts')
            updated_content = stdout.read().decode().strip()
            
            # 重启 DNS 服务（针对华硕路由器）
            if conn.router_type == 'asus':
                client.exec_command('killall -SIGHUP dnsmasq')
            
            # 检查文件内容是否匹配
            if updated_content.strip() != hosts_content.strip():
                flash('文件写入失败：内容不匹配', 'error')
                return redirect(url_for('view_hosts', id=id))
            
            flash('Hosts 文件更新成功！', 'success')
            return redirect(url_for('index'))
        
        except Exception as e:
            app.logger.error(f"更新 Hosts 文件时发生错误: {str(e)}")
            flash(f'更新失败: {str(e)}', 'error')
            return redirect(url_for('view_hosts', id=id))
        finally:
            # 确保关闭连接
            client.close()
    
    except Exception as e:
        app.logger.error(f"连接时发生错误: {str(e)}")
        flash(f'连接失败: {str(e)}', 'error')
        return redirect(url_for('view_hosts', id=id))

@app.route('/delete_connection/<int:id>', methods=['GET', 'POST'])
def delete_connection(id):
    conn = SSHConnection.query.get(id)
    if not conn:
        flash('连接不存在', 'error')
        return redirect(url_for('index'))

    try:
        db.session.delete(conn)
        db.session.commit()
        flash('连接已删除', 'success')
    except Exception as e:
        app.logger.error(f"删除连接时发生错误: {str(e)}")
        flash(f'删除失败: {str(e)}', 'error')

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

