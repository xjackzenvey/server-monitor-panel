from flask import Flask, render_template, jsonify
from flask_cors import CORS
import psutil
import platform
import time
import threading
import json
from datetime import datetime
import os
import sys
import subprocess
import re

# GPU检测标志
GPU_AVAILABLE = False
try:
    # 尝试调用nvidia-smi来检测GPU
    result = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version', '--format=csv,noheader,nounits'],
                          capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print('ok')
        GPU_AVAILABLE = True
except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.SubprocessError):
    GPU_AVAILABLE = False

app = Flask(__name__)
CORS(app)

# 全局变量存储监控数据
monitoring_data = {
    'cpu': {},
    'memory': {},
    'disk': {},
    'network': {},
    'gpu': {},
    'processes': {},
    'system': {}
}

# 网络速率计算
last_network_stats = None
last_network_time = None

# 硬盘读写速率计算
last_disk_stats = None
last_disk_time = None

def get_cpu_info():
    """获取CPU信息"""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        # 获取CPU温度（如果可用）
        cpu_temp = None
        try:
            if hasattr(psutil, 'sensors_temperatures'):
                temps = psutil.sensors_temperatures()
                if 'coretemp' in temps:
                    cpu_temp = temps['coretemp'][0].current
                elif 'cpu_thermal' in temps:
                    cpu_temp = temps['cpu_thermal'][0].current
        except:
            pass
        
        return {
            'usage': cpu_percent,
            'count': cpu_count,
            'frequency': cpu_freq.current if cpu_freq else None,
            'temperature': cpu_temp,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {'error': str(e)}

def get_memory_info():
    """获取内存信息"""
    try:
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return {
            'total': memory.total,
            'available': memory.available,
            'used': memory.used,
            'percentage': memory.percent,
            'swap_total': swap.total,
            'swap_used': swap.used,
            'swap_percentage': swap.percent,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {'error': str(e)}

def get_disk_io():
    """获取硬盘读写速率"""
    global last_disk_stats, last_disk_time
    
    try:
        current_stats = psutil.disk_io_counters()
        current_time = time.time()
        
        if last_disk_stats and last_disk_time:
            time_delta = current_time - last_disk_time
            if time_delta > 0:
                read_speed = (current_stats.read_bytes - last_disk_stats.read_bytes) / time_delta
                write_speed = (current_stats.write_bytes - last_disk_stats.write_bytes) / time_delta
                
                result = {
                    'read_speed': read_speed,
                    'write_speed': write_speed,
                    'read_count': current_stats.read_count,
                    'write_count': current_stats.write_count,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                result = {'error': 'Time delta too small'}
        else:
            result = {
                'read_speed': 0,
                'write_speed': 0,
                'read_count': current_stats.read_count,
                'write_count': current_stats.write_count,
                'timestamp': datetime.now().isoformat()
            }
        
        last_disk_stats = current_stats
        last_disk_time = current_time
        return result
        
    except Exception as e:
        return {'error': str(e)}

def get_network_io():
    """获取网络速率"""
    global last_network_stats, last_network_time
    
    try:
        current_stats = psutil.net_io_counters()
        current_time = time.time()
        
        if last_network_stats and last_network_time:
            time_delta = current_time - last_network_time
            if time_delta > 0:
                upload_speed = (current_stats.bytes_sent - last_network_stats.bytes_sent) / time_delta
                download_speed = (current_stats.bytes_recv - last_network_stats.bytes_recv) / time_delta
                
                result = {
                    'upload_speed': upload_speed,
                    'download_speed': download_speed,
                    'packets_sent': current_stats.packets_sent,
                    'packets_recv': current_stats.packets_recv,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                result = {'error': 'Time delta too small'}
        else:
            result = {
                'upload_speed': 0,
                'download_speed': 0,
                'packets_sent': current_stats.packets_sent,
                'packets_recv': current_stats.packets_recv,
                'timestamp': datetime.now().isoformat()
            }
        
        last_network_stats = current_stats
        last_network_time = current_time
        return result
        
    except Exception as e:
        return {'error': str(e)}

def get_gpu_info():
    """获取GPU信息"""
    if not GPU_AVAILABLE:
        return {'available': False, 'error': 'NVIDIA GPU not available or nvidia-smi not found'}
    
    try:
        # 获取GPU基本信息
        query_fields = 'index,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw'
        result = subprocess.run([
            'nvidia-smi',
            f'--query-gpu={query_fields}',
            '--format=csv,noheader,nounits'
        ], capture_output=True, text=True, timeout=5)
        
        if result.returncode != 0:
            return {'available': False, 'error': f'nvidia-smi failed: {result.stderr}'}
        
        gpu_list = []
        lines = result.stdout.strip().split('\n')
        for line in lines:
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split(',')]
            if len(parts) >= 7:  # 现在只需要7个字段
                try:
                    # 处理可能的"N/A"值
                    def safe_float(value, default=0):
                        if value == 'N/A':
                            return default
                        try:
                            return float(value)
                        except (ValueError, TypeError):
                            return default
                    
                    def safe_int(value, default=0):
                        if value == 'N/A':
                            return default
                        try:
                            return int(float(value))  # 先转float再转int，处理科学计数法
                        except (ValueError, TypeError):
                            return default
                    
                    gpu_info = {
                        'id': safe_int(parts[0]),
                        'name': parts[1],
                        'load': safe_float(parts[2]),
                        'memory_used': safe_int(parts[3]),
                        'memory_total': safe_int(parts[4], 1),  # 避免除零
                        'temperature': safe_int(parts[5]),
                        'power': safe_float(parts[6]),
                        'timestamp': datetime.now().isoformat()
                    }
                    # 计算内存使用百分比
                    if gpu_info['memory_total'] > 0:
                        gpu_info['memory_percentage'] = (gpu_info['memory_used'] / gpu_info['memory_total']) * 100
                    else:
                        gpu_info['memory_percentage'] = 0
                    
                    # 确保所有数值在合理范围内
                    gpu_info['load'] = max(0, min(100, gpu_info['load']))
                    gpu_info['memory_percentage'] = max(0, min(100, gpu_info['memory_percentage']))
                    gpu_info['temperature'] = max(0, min(120, gpu_info['temperature']))
                    
                    gpu_list.append(gpu_info)
                except Exception as e:
                    print(f"Error parsing GPU data: {e}")
                    continue  # 跳过格式错误的行
        
        if gpu_list:
            return {
                'available': True,
                'gpus': gpu_list,
                'count': len(gpu_list)
            }
        else:
            return {'available': False, 'error': 'No GPU data parsed from nvidia-smi'}
            
    except Exception as e:
        return {'available': False, 'error': str(e)}

def get_top_processes():
    """获取CPU和内存占用最高的进程"""
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
            try:
                proc_info = proc.info
                if proc_info['cpu_percent'] is not None and proc_info['memory_percent'] is not None:
                    processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'cpu_percent': proc_info['cpu_percent'],
                        'memory_percent': proc_info['memory_percent'],
                        'memory_used': proc_info['memory_info'].rss if proc_info['memory_info'] else 0
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # 按CPU使用率排序，取前8
        top_cpu = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:8]
        
        # 按内存使用率排序，取前8
        top_memory = sorted(processes, key=lambda x: x['memory_percent'], reverse=True)[:8]
        
        return {
            'top_cpu': top_cpu,
            'top_memory': top_memory,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {'error': str(e)}

def get_system_info():
    """获取系统信息"""
    try:
        return {
            'platform': platform.system(),
            'platform_version': platform.version(),
            'platform_release': platform.release(),
            'architecture': platform.architecture()[0],
            'processor': platform.processor(),
            'hostname': platform.node(),
            'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {'error': str(e)}

def update_monitoring_data():
    """更新监控数据"""
    while True:
        try:
            monitoring_data['cpu'] = get_cpu_info()
            monitoring_data['memory'] = get_memory_info()
            monitoring_data['disk'] = get_disk_io()
            monitoring_data['network'] = get_network_io()
            monitoring_data['gpu'] = get_gpu_info()
            monitoring_data['processes'] = get_top_processes()
            monitoring_data['system'] = get_system_info()
            
            time.sleep(2)  # 每2秒更新一次
        except Exception as e:
            print(f"Error updating monitoring data: {e}")
            time.sleep(5)

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/system')
def api_system():
    """系统信息API"""
    return jsonify(monitoring_data['system'])

@app.route('/api/cpu')
def api_cpu():
    """CPU信息API"""
    return jsonify(monitoring_data['cpu'])

@app.route('/api/memory')
def api_memory():
    """内存信息API"""
    return jsonify(monitoring_data['memory'])

@app.route('/api/disk')
def api_disk():
    """硬盘信息API"""
    return jsonify(monitoring_data['disk'])

@app.route('/api/network')
def api_network():
    """网络信息API"""
    return jsonify(monitoring_data['network'])

@app.route('/api/gpu')
def api_gpu():
    """GPU信息API"""
    return jsonify(monitoring_data['gpu'])

@app.route('/api/processes')
def api_processes():
    """进程信息API"""
    return jsonify(monitoring_data['processes'])

@app.route('/api/all')
def api_all():
    """所有监控数据API"""
    return jsonify(monitoring_data)

if __name__ == '__main__':
    # 启动监控线程
    monitoring_thread = threading.Thread(target=update_monitoring_data, daemon=True)
    monitoring_thread.start()
    
    # 等待初始数据
    time.sleep(3)
    
    print("Starting server monitoring panel...")
    print("Server will be available at: http://0.0.0.0:60000")
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=60000, debug=False, threaded=True)