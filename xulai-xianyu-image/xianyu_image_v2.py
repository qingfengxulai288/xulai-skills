"""
闲鱼实拍风商品配图生成器 v2
特点：看起来像实拍，不是设计图；规避违禁词；信息密度低
"""
import sys, os, json, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'media', 'xianyu')
os.makedirs(OUTPUT_DIR, exist_ok=True)

FONT_PATHS = ['C:/Windows/Fonts/msyhbd.ttc','C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/simhei.ttf']

def get_font(size=40, bold=False):
    fp = 'C:/Windows/Fonts/msyh.ttc'
    if os.path.exists(fp):
        return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def add_noise(img, intensity=10):
    """加点噪点颗粒感，看起来像手机实拍"""
    from random import randint
    draw = ImageDraw.Draw(img)
    for _ in range(intensity * 100):
        x = randint(0, img.width-1)
        y = randint(0, img.height-1)
        v = randint(-15, 15)
        c = tuple(max(0,min(255,p+v)) for p in img.getpixel((x,y)))
        draw.point((x,y), fill=c)
    return img

def make_realistic_background(width=800, height=1000):
    """近似木桌/白墙的实拍背景"""
    from random import randint
    base = (randint(230,250), randint(220,245), randint(200,235))
    img = Image.new('RGB', (width, height), base)
    # 加轻微纹理
    draw = ImageDraw.Draw(img)
    for _ in range(2000):
        x = randint(0, width-1)
        y = randint(0, height-1)
        v = randint(-8, 8)
        c = tuple(max(0,min(255,p+v)) for p in base)
        draw.point((x,y), fill=c)
    return img

def template_real_shot(info):
    """实拍风模板：像有人用手机拍的桌上照片"""
    title = info.get('title', '技能培训')
    price = info.get('price', '')
    points = info.get('points', [])
    
    width, height = 800, 1000
    img = make_realistic_background(width, height)
    draw = ImageDraw.Draw(img)
    
    font_big = get_font(46)
    font_mid = get_font(32)
    font_small = get_font(26)
    
    # 中央白色"纸片"（像一张打印纸放在桌上）
    card_x, card_y = 40, 60
    card_w, card_h = 720, 520
    draw.rounded_rectangle(
        (card_x, card_y, card_x+card_w, card_y+card_h),
        radius=8, fill=(255,255,255), outline=(200,200,200), width=1
    )
    
    # 标题（手写感）
    draw.text((100, 100), title, fill=(50,50,50), font=font_big)
    
    # 分隔线
    draw.line((100, 160, 700, 160), fill=(230,230,230), width=2)
    
    # 卖点（简洁）
    y = 200
    for p in points[:3]:
        draw.text((100, y), f'▸ {p}', fill=(80,80,80), font=font_mid)
        y += 55
    
    # 价格（手写标签）
    if price:
        draw.rounded_rectangle((100, y+20, 300, y+80), radius=6, fill=(255,70,50,30))
        draw.text((120, y+30), f'¥{price}', fill=(200,50,30), font=font_big)
    
    # 底部小字
    draw.text((100, card_y+card_h-50), '山东 | 线下培训 | 正规考试', fill=(180,180,180), font=font_small)
    
    # 加一些"阴影"和"纸角折痕"
    shadow = Image.new('RGBA', (width, height), (0,0,0,0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        (card_x+5, card_y+5, card_x+card_w+5, card_y+card_h+8),
        radius=8, fill=(0,0,0,15)
    )
    img = Image.alpha_composite(img.convert('RGBA'), shadow).convert('RGB')
    
    # 噪点（实拍感）
    add_noise(img, 3)
    
    path = os.path.join(OUTPUT_DIR, f'{hashlib.md5(title.encode()).hexdigest()[:8]}_实拍风.png')
    img.save(path, quality=85)
    return path

def template_process_card(info):
    """流程说明卡：报名→培训→考试→拿证"""
    title = info.get('title', '')
    price = info.get('price', '')
    region = info.get('region', '')
    
    width, height = 800, 1000
    img = make_realistic_background(width, height)
    
    # 白色底卡
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((30, 30, 770, 970), radius=12, fill=(255,255,255))
    
    font_big = get_font(42)
    font_mid = get_font(30)
    
    draw.text((60, 60), title, fill=(50,50,50), font=font_big)
    
    # 流程图
    steps = [
        ('📋', '报名', '提交资料\n身份证+照片'),
        ('📚', '培训', '线上刷题\n线下实操'),
        ('✏️', '考试', '理论+实操\n认字即过'),
        ('🎯', '发证', '考试通过\n30天内拿证')
    ]
    
    y = 150
    for icon, s_title, s_desc in steps:
        # 编号圆
        draw.ellipse((70, y, 120, y+50), fill=(255,107,53))
        draw.text((83, y+8), icon, fill=(255,255,255), font=font_mid)
        
        draw.text((140, y+5), s_title, fill=(50,50,50), font=font_mid)
        draw.text((140, y+45), s_desc, fill=(140,140,140), font=font_mid)
        
        # 箭头（除了最后一个）
        if y < 600:
            draw.line((90, y+70, 90, y+100), fill=(200,200,200), width=2)
        
        y += 130
    
    if price:
        draw.rounded_rectangle((60, 780, 400, 840), radius=8, fill=(255,240,235))
        draw.text((80, 790), f'培训费用 ¥{price}', fill=(200,50,30), font=font_mid)
    
    if region:
        draw.text((60, 880), f'地区：{region}', fill=(160,160,160), font=font_mid)
    
    add_noise(img, 2)
    
    path = os.path.join(OUTPUT_DIR, f'{hashlib.md5(title.encode()).hexdigest()[:8]}_流程卡.png')
    img.save(path, quality=85)
    return path

def generate(info_json):
    info = json.loads(info_json) if isinstance(info_json, str) else info_json
    paths = []
    paths.append(template_real_shot(info))
    paths.append(template_process_card(info))
    return {'ok': True, 'paths': paths}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "msg": "用法: python xianyu_image_v2.py '{}'"}))
        sys.exit(1)
    result = generate(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
