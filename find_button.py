"""
查询按钮定位工具
帮助找到 fluxWMS 查询按钮的坐标
"""

import pyautogui
import time
import json


def get_mouse_position():
    """获取当前鼠标位置"""
    print("📍 移动鼠标到查询按钮上，然后按 Ctrl+C 获取坐标...\n")
    
    try:
        while True:
            x, y = pyautogui.position()
            print(f"\r当前坐标：X={x:4d}, Y={y:4d}", end='', flush=True)
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n")
        x, y = pyautogui.position()
        print(f"✅ 查询按钮坐标：X={x}, Y={y}")
        return x, y


def capture_query_button():
    """截图查询按钮"""
    print("📸 截图工具")
    print("说明：")
    print("  1. 将 fluxWMS 窗口放到屏幕可见位置")
    print("  2. 运行此脚本")
    print("  3. 按提示操作")
    print()
    
    input("准备好后按 Enter 键...")
    
    print("\n📍 请用鼠标框选查询按钮区域...")
    print("   方法：点击并按住鼠标左键，拖动到查询按钮右下角，然后松开")
    
    # 等待用户操作
    time.sleep(2)
    
    # 获取屏幕截图
    screenshot = pyautogui.screenshot()
    
    # 保存截图
    filename = 'query_button.png'
    screenshot.save(filename)
    print(f"\n✅ 截图已保存到：{filename}")
    print(f"💡 提示：使用此图像进行图像识别")


def test_click_position():
    """测试点击位置"""
    print("🧪 测试点击位置")
    print()
    
    # 读取保存的坐标
    try:
        with open('button_position.json', 'r') as f:
            pos = json.load(f)
            x = pos['x']
            y = pos['y']
    except:
        print("❌ 未找到保存的坐标文件")
        print("💡 请先运行：python find_button.py get_position")
        return
    
    print(f"将要点击的坐标：X={x}, Y={y}")
    print("⚠️  请确保 fluxWMS 窗口已打开并可见")
    print()
    
    countdown = 5
    for i in range(countdown, 0, -1):
        print(f"\r{i} 秒后点击...", end='', flush=True)
        time.sleep(1)
    
    print("\n")
    pyautogui.click(x, y)
    print(f"✅ 已点击坐标 ({x}, {y})")
    print("💡 如果点击位置不对，请重新获取坐标")


if __name__ == '__main__':
    import sys
    
    print("=" * 80)
    print("🔍 查询按钮定位工具")
    print("=" * 80)
    print()
    print("请选择操作：")
    print("  1. 获取鼠标位置 (get_position)")
    print("  2. 截图查询按钮 (capture)")
    print("  3. 测试点击位置 (test)")
    print()
    
    if len(sys.argv) > 1:
        action = sys.argv[1]
    else:
        action = input("请输入操作编号 (1/2/3): ").strip()
    
    if action == '1' or action == 'get_position':
        x, y = get_mouse_position()
        # 保存坐标
        with open('button_position.json', 'w') as f:
            json.dump({'x': x, 'y': y}, f)
        print(f"✅ 坐标已保存到 button_position.json")
    
    elif action == '2' or action == 'capture':
        capture_query_button()
    
    elif action == '3' or action == 'test':
        test_click_position()
    
    else:
        print("❌ 未知操作")
