"""
徐来闲鱼商品配图器 - 给商品信息，生成闲鱼风格商品展示图
用法: python xianyu_image.py '{"title":"叉车证","price":"XXX","points":["卖点1","卖点2"]}'
输出: media/xianyu/xxx.png
"""
import sys, os, json, hashlib
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'media', 'xianyu')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 字体
FONT_PATHS = [
    'C:/Windows/Fonts/msyhbd.ttc',     # 微软雅黑粗体
    'C:/Windows/Fonts/msyh.ttc',       # 微软雅黑
    'C:/Windows/Fonts/simhei.ttf',     # 黑体
    'C:/Windows/Fonts/simsun.ttc',     # 宋体
]

def get_font(size=40, bold=False):
    for fp in FONT_PATHS:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except:
                continue
    return ImageFont.load_default()

def draw_rounded_rect(draw, xy, radius=10, fill=None, outline=None):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline)

def template_white_card(info):
    """模板1: 简约白底信息卡"""
    title = info.get('title', '商品')
    price = info.get('price', '')
    points = info.get('points', [])
    tag = info.get('tag', '')
    
    width, height = 800, 1000
    img = Image.new('RGB', (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # 顶部色块
    draw_rounded_rect(draw, (0, 0, width, 180), fill=(255, 107, 53))
    font_title = get_font(48, bold=True)
    bbox = draw.textbbox((0, 0), title, font=font_title)
    draw.text(((width - (bbox[2]-bbox[0]))//2, 60), title, fill=(255,255,255), font=font_title)
    
    if tag:
        font_tag = get_font(28)
        draw_rounded_rect(draw, (width//2-80, 130, width//2+80, 170), fill=(255,200,0))
        draw.text((width//2-len(tag)*14, 135), tag, fill=(0,0,0), font=font_tag)
    
    # 价格
    if price:
        font_price = get_font(56, bold=True)
        bbox = draw.textbbox((0, 0), f'¥{price}', font=font_price)
        draw.text(((width - (bbox[2]-bbox[0]))//2, 220), f'¥{price}', fill=(255, 107, 53), font=font_price)
    
    # 卖点列表
    font_point = get_font(32)
    y = 340
    for p in points:
        # 圆点
        draw.ellipse((100, y+12, 120, y+32), fill=(255, 107, 53))
        draw.text((140, y+5), p, fill=(50,50,50), font=font_point)
        y += 55
    
    # 底部水印
    font_bottom = get_font(24)
    draw.text((width//2-120, height-60), '官网可查·全国通用', fill=(180,180,180), font=font_bottom)
    
    path = os.path.join(OUTPUT_DIR, f'{hashlib.md5(title.encode()).hexdigest()[:8]}_白底卡.png')
    img.save(path)
    return path

def template_info_card(info):
    """模板2: 信息卡片 — 证样图+考试时间+地区+价格"""
    title = info.get('title', '')
    price = info.get('price', '')
    points = info.get('points', [])
    region = info.get('region', '全国')
    time_info = info.get('time', '')
    
    width, height = 800, 1000
    img = Image.new('RGB', (width, height), (245, 245, 250))
    draw = ImageDraw.Draw(img)
    
    # 内容卡片
    draw_rounded_rect(draw, (20, 20, width-20, height-20), radius=16, fill=(255,255,255))
    
    # 标题
    font_title = get_font(42, bold=True)
    draw.text((50, 50), title, fill=(20,20,20), font=font_title)
    
    # 分隔线
    draw.line((50, 120, width-50, 120), fill=(230,230,230), width=2)
    
    # 信息项
    items = []
    if region:
        items.append(('📍 地区', region))
    if time_info:
        items.append(('📅 考试', time_info))
    if price:
        items.append(('💰 价格', f'¥{price}'))
    
    font_label = get_font(28)
    font_value = get_font(32, bold=True)
    y = 160
    for label, value in items:
        draw.text((50, y), label, fill=(150,150,150), font=font_label)
        draw.text((50, y+35), value, fill=(255, 107, 53), font=font_value)
        y += 100
    
    # 卖点
    y += 20
    font_point = get_font(28)
    for p in points:
        draw.text((50, y), f'✅ {p}', fill=(60,60,60), font=font_point)
        y += 45
    
    # 底部
    font_bottom = get_font(24)
    draw.text((50, height-80), '▶ 正规渠道 · 官网可查 · 全国通用', fill=(100,100,100), font=font_bottom)
    
    path = os.path.join(OUTPUT_DIR, f'{hashlib.md5(title.encode()).hexdigest()[:8]}_信息卡.png')
    img.save(path)
    return path

def generate(info_json):
    """生成所有模板的配图"""
    info = json.loads(info_json) if isinstance(info_json, str) else info_json
    paths = []
    paths.append(template_white_card(info))
    paths.append(template_info_card(info))
    return {'ok': True, 'paths': paths}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "msg": "用法: python xianyu_image.py '{\"title\":\"叉车证\",\"price\":\"XXX\"}'"}))
        sys.exit(1)
    
    try:
        result = generate(sys.argv[1])
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        print(json.dumps({"ok": False, "msg": str(e)}))
