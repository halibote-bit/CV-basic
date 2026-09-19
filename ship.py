# ====================================================================
# 导入模块
# --------------------------------------------------------------------
# PyScript 里用特殊的导入方式访问浏览器 API：
# - pyscript.window: 对应 JavaScript 的 window 对象
# - pyscript.document: 对应 JavaScript 的 document 对象
# - js: 直接访问 JavaScript 全局对象（如 THREE）
# - create_proxy: 把 Python 函数转成 JavaScript 回调（事件绑定需要）
# ====================================================================

from pyscript import window, document
# ↑ pyscript 模块提供浏览器 API 的 Python 包装
#   window → window 对象（整个浏览器窗口）
#   document → document 对象（整个网页）

import js
# ↑ js 模块可以直接访问 JavaScript 全局对象
#   写法：js.THREE、js.console.log() 等

from pyodide.ffi import create_proxy
# ↑ create_proxy：把 Python 函数转成 JavaScript 能调用的"回调函数"
#   因为 JavaScript 事件（如 onclick）只能传 JS 函数，Python 函数需要转换
#   这是 PyScript 绑定 DOM 事件的关键

import math
# ↑ Python 的数学模块，用 sin/cos 函数

# ====================================================================
# 全局变量声明（需要在多个函数间共享）
# ====================================================================

scene = None
camera = None
renderer = None
shipGroup = None

yaw = 0.6
pitch = 0.35
dist = 35

dragging = False
lastX = 0
lastY = 0

# 触摸事件相关变量
touching = False
lastTouchX = 0
lastTouchY = 0
lastPinchDist = 0

# ====================================================================
# 第 0 步：用 Python 动态创建 UI 元素（替代 HTML 里的标签）
# ====================================================================

def create_ui():
    """用 Python 代码创建页面上的所有 UI 元素"""

    # ↓ 创建左上角提示框
    tip = document.createElement("div")
    tip.id = "tip"
    tip.innerHTML = """
        🚀 我的飞船（PyScript版 - 用Python写的！）<br>
        <span style="color:#7ec8e3">想改形状？去代码里改 SHIP 数据，刷新页面即可</span>
    """
    tip.style.cssText = """
        position:fixed; top:10px; left:10px; padding:10px 14px;
        background:rgba(0,0,0,.6); border:1px solid #345;
        border-radius:8px; font-size:13px;
    """
    document.body.appendChild(tip)

    # ↓ 创建左下角工具条
    bar = document.createElement("div")
    bar.id = "bar"
    bar.style.cssText = "position:fixed; bottom:10px; left:10px; font-size:13px;"

    # 复选框 + 标签
    label = document.createElement("label")
    checkbox = document.createElement("input")
    checkbox.type = "checkbox"
    checkbox.id = "auto"
    checkbox.checked = True
    label.appendChild(checkbox)
    label.appendChild(document.createTextNode(" 自动旋转"))
    bar.appendChild(label)

    # 导出按钮
    btn = document.createElement("button")
    btn.id = "exportBtn"
    btn.textContent = "导出为 JSON 文件"
    btn.style.cssText = """
        font-size:13px; padding:6px 14px; border-radius:6px;
        border:1px solid #345; background:#16233a; color:#cfe4ff; cursor:pointer;
    """
    bar.appendChild(btn)

    # 操作提示文字
    hint = document.createElement("span")
    hint.style.color = "#567"
    hint.textContent = "（拖动=旋转 滚轮=缩放 / 手机：单指拖动 双指缩放）"
    bar.appendChild(hint)

    document.body.appendChild(bar)

    # ↓ 创建居中加载提示
    loading = document.createElement("div")
    loading.id = "loading"
    loading.textContent = "⏳ 正在加载 PyScript 和 Three.js，请稍候..."
    loading.style.cssText = """
        position:fixed; top:50%; left:50%; transform:translate(-50%,-50%);
        color:#7ec8e3; font-size:18px; z-index:999;
    """
    document.body.appendChild(loading)


# ====================================================================
# 第 1 步：自己"捏"数据（和原版完全一样，只是用 Python 语法）
# --------------------------------------------------------------------
# 这里用 Python 的字典和列表来定义数据结构
# 等价于原版的 JavaScript 对象
# ====================================================================

SHIP = {
    "name": "我的第一艘船",        # 字典的键值对
    "parts": [
        # ↓ 每个零件一个字典，5 个字段：
        { "name":"船头",   "shape":"cone",     "size":[3, 8, 3],   "pos":[0, 0, -9], "color":"#7ec8e3" },
        { "name":"主体",   "shape":"box",      "size":[4, 3, 12],  "pos":[0, 0,  0], "color":"#4a6fa5" },
        { "name":"舰桥",   "shape":"box",      "size":[2, 1.5, 3], "pos":[0, 2, -2], "color":"#d9a441" },
        { "name":"左引擎", "shape":"cylinder", "size":[1.2, 5, 0], "pos":[-2.5, 0, 8], "color":"#e07a5f" },
        { "name":"右引擎", "shape":"cylinder", "size":[1.2, 5, 0], "pos":[ 2.5, 0, 8], "color":"#e07a5f" },
        { "name":"货舱",   "shape":"box",      "size":[1.5, 1.5, 6], "pos":[0, -2.2, 1], "color":"#6a9e7c" },
        # shape: 形状类型  size: 尺寸列表  pos: 坐标 [x左右, y上下, z前后]
        # z 轴负方向 = 船头朝前；color 用十六进制颜色字符串
    ]
}


def init_scene():
    """初始化 3D 场景的主逻辑"""
    global scene, camera, renderer, shipGroup

    # ====================================================================
    # 第 2 步：搭 3D 舞台 —— 任何 Three.js 程序都从这三样开始
    # ====================================================================
    # Python 里调用 JavaScript 类/函数：js.类名(参数)
    # ====================================================================

    scene = js.THREE.Scene.new()
    # ↑ 舞台：一个三维空间，之后所有 3D 物体都要 add 进来才会显示
    # .new() 是 Pyodide 调用 JavaScript 构造函数的方式

    camera = js.THREE.PerspectiveCamera.new(50, window.innerWidth / window.innerHeight, 0.1, 2000)
    # ↑ 摄像机：决定"从哪个角度看、看到多大范围"
    # 4 个参数：50=视角广角(度数越小望远镜效果越强)
    #           innerWidth/innerHeight = 画面宽高比（innerWidth 是浏览器窗口宽度）
    #           0.1 和 2000 = 最近/最远裁剪距离

    renderer = js.THREE.WebGLRenderer.new(js.Object.new(antialias=True))
    # ↑ 渲染器：真正干活的"画笔"，用显卡的 WebGL 技术把 3D 画成 2D 图像
    # js.Object.new(antialias=True) 相当于 JS 的 { antialias: true }

    renderer.setSize(window.innerWidth, window.innerHeight)
    # ↑ 设定画布尺寸 = 整个浏览器窗口大小

    document.body.appendChild(renderer.domElement)
    # ↑ renderer.domElement 就是它生成的 <canvas> 画布
    # appendChild = 把画布塞到页面 body 的最后 → 3D 画面出现在网页上

    scene.add(js.THREE.AmbientLight.new(0x888888, 1))
    # ↑ 环境光：像阴天的光，从四面八方均匀照，保证没有一块是纯黑
    # 0x888888 = 中灰色（0x 开头是十六进制数）；1 = 强度

    sun = js.THREE.DirectionalLight.new(0xffffff, 2)
    # ↑ 平行光：像太阳，从一个方向照过来，产生明暗面 → 立体感的来源

    sun.position.set(30, 50, 20)
    # ↑ 设定光源方位（右上前方），照出来的阴影方向就由它决定

    scene.add(sun)
    # ↑ 光也要 add 进舞台，不 add 等于没开灯

    # ====================================================================
    # 第 3 步：把数据变成 3D 物体（本页核心！）
    # 一个 3D 物体(mesh) = 几何体(形状) + 材质(颜色质感)
    # ====================================================================

    shipGroup = js.THREE.Group.new()
    # ↑ Group = 空的"包装盒"，本身看不见；把零件都装进去，
    # 以后整体移动/旋转这个 Group，所有零件跟着动

    scene.add(shipGroup)
    # ↑ 包装盒放进舞台

    # ↓ 遍历每个零件：parts 是列表，for 循环和 Python 一样
    for p in SHIP["parts"]:
        # ↑ 遍历数组：parts 里有几个零件，循环体就执行几次；p 依次是每个零件字典

        size = p["size"]   # 方便后面引用
        pos = p["pos"]     # 方便后面引用

        # ↓ 根据 shape 字段创建不同的几何体
        if p["shape"] == "box":
            # 长方体：参数 = 宽, 高, 深
            geo = js.THREE.BoxGeometry.new(size[0], size[1], size[2])

        elif p["shape"] == "cone":
            # 圆锥：参数 = 底面半径, 高度, 8(底面用八边形近似)
            geo = js.THREE.ConeGeometry.new(size[0], size[1], 8)

        elif p["shape"] == "cylinder":
            # 圆柱：参数 = 上半径, 下半径, 高度, 10(圆周分段数)
            geo = js.THREE.CylinderGeometry.new(size[0], size[0], size[1], 10)

        # ↑ Python 没有 switch，用 if-elif 代替

        # ↓ 创建材质
        mat = js.THREE.MeshStandardMaterial.new(js.Object.new(
            color=p["color"],
            metalness=0.5,
            roughness=0.4
        ))
        # ↑ 材质：color 用数据里的颜色；metalness 金属感(0~1)；roughness 粗糙度

        mesh = js.THREE.Mesh.new(geo, mat)
        # ↑ 把几何体和材质组装成一个真正的 3D 物体

        mesh.position.set(pos[0], pos[1], pos[2])
        # ↑ 最关键的一行！把数据里的坐标 [x,y,z] 设成物体的位置

        shipGroup.add(mesh)
        # ↑ 零件装进包装盒

    # ====================================================================
    # 第 4 步：绑定事件和启动动画
    # ====================================================================

    # ↓ 把 Python 函数转成 JavaScript 回调（关键步骤！）
    mousedown_proxy = create_proxy(on_mousedown)
    mousemove_proxy = create_proxy(on_mousemove)
    mouseup_proxy = create_proxy(on_mouseup)
    wheel_proxy = create_proxy(on_wheel)
    export_proxy = create_proxy(export_json)
    animate_proxy = create_proxy(animate)

    # ↓ 触摸事件代理（手机端交互）
    touchstart_proxy = create_proxy(on_touchstart)
    touchmove_proxy = create_proxy(on_touchmove)
    touchend_proxy = create_proxy(on_touchend)

    # ↓ 绑定事件到 Canvas
    renderer.domElement.addEventListener("mousedown", mousedown_proxy)
    window.addEventListener("mousemove", mousemove_proxy)
    window.addEventListener("mouseup", mouseup_proxy)
    renderer.domElement.addEventListener("wheel", wheel_proxy)

    # ↓ 绑定触摸事件（手机端）
    renderer.domElement.addEventListener("touchstart", touchstart_proxy)
    window.addEventListener("touchmove", touchmove_proxy)
    window.addEventListener("touchend", touchend_proxy)

    # ↓ 绑定导出按钮
    document.getElementById("exportBtn").addEventListener("click", export_proxy)

    # ↓ 启动动画循环
    window.requestAnimationFrame(animate_proxy)


def on_mousedown(event):
    """鼠标按下事件处理函数"""
    global dragging, lastX, lastY
    dragging = True
    lastX = event.clientX
    lastY = event.clientY


def on_mousemove(event):
    """鼠标移动事件处理函数"""
    global yaw, pitch, lastX, lastY, dragging

    if not dragging:
        return
        # ↑ 没在拖动就什么都不做直接返回

    # 计算鼠标移动量
    delta_x = event.clientX - lastX
    delta_y = event.clientY - lastY

    yaw += delta_x * 0.01
    # ↑ 鼠标往右移了多少像素，水平角就加多少(乘0.01调成合适灵敏度)

    pitch += delta_y * 0.01
    # ↑ 鼠标往下移，抬头角增大

    # 限制 pitch 在 -1.4~1.4 弧度之间
    if pitch > 1.4:
        pitch = 1.4
    elif pitch < -1.4:
        pitch = -1.4
    # ↑ 防止相机翻到船底下"晕头转向"

    lastX = event.clientX
    lastY = event.clientY
    # ↑ 记住当前位置，下一帧计算"又移动了多少"


def on_mouseup(event):
    """鼠标松开事件处理函数"""
    global dragging
    dragging = False


def on_wheel(event):
    """滚轮事件处理函数"""
    global dist
    # deltaY > 0 表示向后滚（拉远），否则向前滚（拉近）
    if event.deltaY > 0:
        dist *= 1.1
    else:
        dist *= 0.9


# ====================================================================
# 第 4.5 步：触摸事件支持（手机端交互）
# 原理：用触摸事件模拟鼠标事件，单指拖动=旋转，双指捏合=缩放
# ====================================================================

def on_touchstart(event):
    """触摸开始事件处理函数"""
    global touching, lastTouchX, lastTouchY, lastPinchDist

    # event.touches 存储所有触摸点
    if len(event.touches) == 1:
        # 单指触摸：开始拖动旋转
        touching = True
        lastTouchX = event.touches[0].clientX
        lastTouchY = event.touches[0].clientY
    elif len(event.touches) == 2:
        # 双指触摸：准备缩放
        touching = False
        dx = event.touches[0].clientX - event.touches[1].clientX
        dy = event.touches[0].clientY - event.touches[1].clientY
        lastPinchDist = math.sqrt(dx * dx + dy * dy)
        # ↑ 计算两指距离，用于判断是张开还是捏合


def on_touchmove(event):
    """触摸移动事件处理函数"""
    global yaw, pitch, lastTouchX, lastTouchY, touching, lastPinchDist, dist

    if len(event.touches) == 1 and touching:
        # 单指移动：实现旋转（和鼠标拖动逻辑完全一样）
        x = event.touches[0].clientX
        y = event.touches[0].clientY

        delta_x = x - lastTouchX
        delta_y = y - lastTouchY

        yaw += delta_x * 0.01
        pitch += delta_y * 0.01

        # 限制 pitch 角度范围
        if pitch > 1.4:
            pitch = 1.4
        elif pitch < -1.4:
            pitch = -1.4

        lastTouchX = x
        lastTouchY = y

    elif len(event.touches) == 2:
        # 双指移动：实现缩放（pinch 手势）
        dx = event.touches[0].clientX - event.touches[1].clientX
        dy = event.touches[0].clientY - event.touches[1].clientY
        pinchDist = math.sqrt(dx * dx + dy * dy)

        if lastPinchDist > 0:
            # 如果距离变大了（双指张开），就缩小（拉近）
            # 如果距离变小了（双指捏合），就放大（拉远）
            if pinchDist > lastPinchDist:
                dist *= 0.95
            else:
                dist *= 1.05

        lastPinchDist = pinchDist


def on_touchend(event):
    """触摸结束事件处理函数"""
    global touching, lastPinchDist
    touching = False
    lastPinchDist = 0
    # ↑ 手指离开屏幕：结束触摸状态，重置缩放距离


def export_json(event):
    """导出 JSON 文件的函数"""
    import json
    # ↑ Python 标准库的 json 模块，直接把字典转成 JSON 字符串

    text = json.dumps(SHIP, indent=2, ensure_ascii=False)
    # ↑ json.dumps = Python字典 → JSON文本
    # indent=2 = 每层缩进2空格(好看)
    # ensure_ascii=False = 保留中文，不转义

    # ↓ 创建 Blob 下载（和原版思路一样，但用 Python 语法调用 JS）
    blob = js.Blob.new([text], { "type": "application/json" })
    a = document.createElement("a")
    a.href = js.URL.createObjectURL(blob)
    a.download = "my_ship.json"
    a.click()


def animate(timestamp):
    """动画循环函数，会被反复调用"""
    global yaw

    # 创建代理用于递归调用
    animate_proxy = create_proxy(animate)

    # 请求下一帧（和原版 requestAnimationFrame 原理相同）
    window.requestAnimationFrame(animate_proxy)

    # 检查"自动旋转"复选框
    auto_checkbox = document.getElementById("auto")
    if auto_checkbox.checked:
        yaw += 0.005
        # ↑ 勾了自动旋转 → 每帧水平角加一点点 → 相机绕着船缓慢转圈

    # 计算相机位置（球坐标转直角坐标）
    # Python 用 math.sin / math.cos
    camera.position.x = math.sin(yaw) * math.cos(pitch) * dist
    camera.position.y = math.sin(pitch) * dist
    camera.position.z = math.cos(yaw) * math.cos(pitch) * dist

    camera.lookAt(0, 0, 0)
    # ↑ 让镜头始终盯着原点(0,0,0)——飞船中心

    renderer.render(scene, camera)
    # ↑ 真正的"画"：以 camera 的视角把 scene 里的一切画到画布上


# ====================================================================
# 启动入口：等待 Three.js 加载完成后再执行
# ====================================================================

def main():
    """主入口函数：确保 Three.js 加载完成后再执行"""
    global scene, camera, renderer, shipGroup

    # 检查 Three.js 是否已加载
    if not hasattr(js, 'THREE') or js.THREE is None:
        # 还没加载，等 100ms 后重试
        window.setTimeout(create_proxy(main), 100)
        return

    # 加载完成后隐藏提示
    loading_div = document.getElementById("loading")
    if loading_div:
        loading_div.style.display = "none"

    # 开始执行主逻辑
    init_scene()


# 先创建 UI，再启动主入口
create_ui()
main()

# ====================================================================
# 总结：PyScript 版 vs 原版 JavaScript 版
# --------------------------------------------------------------------
# 1. 语法差异：
#    - JS: const x = 1;  →  Python: x = 1
#    - JS: if (a === "box")  →  Python: if a == "box"
#    - JS: array.forEach(x => ...)  →  Python: for x in array:
#    - JS: obj.prop  →  Python: obj["prop"] 或 obj.prop（PyScript 支持两种）
#
# 2. 调用 JS 库：
#    - 用 js.模块名 访问全局 JS 对象（如 js.THREE）
#    - 用 .new() 调用构造函数
#    - 用 create_proxy() 把 Python 函数转成 JS 回调
#
# 3. 优势：
#    - 可以用纯 Python 写前端逻辑
#    - 能用 Python 丰富的标准库（如 json, math）
#    - 代码更简洁易懂
#
# 4. 劣势：
#    - 首次加载需要下载 Pyodide（约 10MB），有初始加载时间
#    - 性能略低于原生 JavaScript
#    - 部分 JS 库需要特殊适配
# ====================================================================