import threading
import time
import serial  # 来自 pyserial 库

# 全局标志：控制目标任务的启动/停止
task_running = False
task_thread = None

# --------------------------
# 目标任务：你需要控制的Python代码
# --------------------------
def target_task():
    """示例：被控制的任务（替换为你的业务逻辑）"""
    global task_running
    while task_running:
        print("[任务运行中] 执行操作...")
        time.sleep(1)  # 模拟任务耗时
    print("[任务已停止]")

# --------------------------
# 串口指令处理逻辑
# --------------------------
def handle_command(command):
    """根据手机发送的指令控制任务"""
    global task_running, task_thread
    command = command.strip().lower()
    
    if command == "start" and not task_running:
        print("收到启动指令，开始执行任务...")
        task_running = True
        task_thread = threading.Thread(target=target_task)
        task_thread.daemon = True
        task_thread.start()
        return "任务已启动"
    
    elif command == "stop" and task_running:
        print("收到停止指令，终止任务...")
        task_running = False
        if task_thread and task_thread.is_alive():
            task_thread.join()
        return "任务已停止"
    
    elif command == "status":
        return f"当前状态：{'运行中' if task_running else '已停止'}"
    
    else:
        return "未知指令！支持：start/stop/status"

# --------------------------
# 监听虚拟串口（蓝牙连接）
# --------------------------
def serial_listener():
    # 配置串口（与手机端波特率一致，默认9600）
    ser = serial.Serial(
        port="/dev/rfcomm0",  # 蓝牙虚拟串口
        baudrate=9600,
        timeout=1  # 读取超时时间（秒）
    )
    
    if not ser.isOpen():
        ser.open()
    print("串口监听启动，等待手机连接...")
    
    try:
        while True:
            # 读取串口数据（手机发送的指令）
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)  # 读取所有可用数据
                command = data.decode("utf-8")
                print(f"收到指令：{command}")
                
                # 处理指令并返回结果
                response = handle_command(command)
                ser.write(response.encode("utf-8"))  # 向手机发送响应
            
            time.sleep(0.1)  # 降低CPU占用
    
    except Exception as e:
        print(f"串口通信错误：{e}")
    
    finally:
        ser.close()
        print("串口监听已关闭")

# --------------------------
# 启动程序
# --------------------------
if __name__ == "__main__":
    serial_listener()
