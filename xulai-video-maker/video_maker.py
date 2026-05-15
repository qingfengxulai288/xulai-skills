"""
徐来视频制作器 - 文案→带字幕配音视频
用法: python video_maker.py <文案文件路径或直接文字>
输出: media/videos/xxx_成品.mp4
"""
import sys, os, json, hashlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'media', 'videos')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def text_to_image(text, width=1080, height=1920, font_size=40):
    """将每段文案转为图片帧"""
    # 中文字体
    font_paths = [
        'C:/Windows/Fonts/msyh.ttc',      # 微软雅黑
        'C:/Windows/Fonts/simhei.ttf',     # 黑体
        'C:/Windows/Fonts/simsun.ttc',     # 宋体
    ]
    font_path = None
    for fp in font_paths:
        if os.path.exists(fp):
            font_path = fp
            break
    
    frames = []
    # 按句分段
    sentences = [s.strip() for s in text.replace('\n', '。').split('。') if s.strip()]
    chunk_size = max(1, len(sentences) // 20)  # 20帧左右
    
    for i in range(0, len(sentences), chunk_size):
        chunk = '。'.join(sentences[i:i+chunk_size])
        
        img = Image.new('RGB', (width, height), (30, 30, 30))
        draw = ImageDraw.Draw(img)
        
        if font_path:
            font = ImageFont.truetype(font_path, font_size)
        else:
            font = ImageFont.load_default()
        
        # 多行文字居中
        lines = []
        words = chunk
        line_max = 20
        while len(words) > line_max:
            lines.append(words[:line_max])
            words = words[line_max:]
        if words:
            lines.append(words)
        
        y_start = height // 2 - len(lines) * font_size // 2
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            draw.text(((width - tw)//2, y_start), line, fill=(255,255,255), font=font)
            y_start += font_size + 10
        
        frame_path = tempfile.mktemp(suffix='.png')
        img.save(frame_path)
        frames.append(frame_path)
    
    return frames

def make_video(text, output_name=None):
    """生成带字幕的视频"""
    hash_id = hashlib.md5(text.encode()).hexdigest()[:8]
    
    # 生成图片帧
    frames = text_to_image(text)
    
    if not output_name:
        output_name = f'{hash_id}_成品.mp4'
    output_path = os.path.join(OUTPUT_DIR, output_name)
    
    # 用ffmpeg合成视频
    try:
        # 检查ffmpeg
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        
        # 创建帧列表文件
        list_file = tempfile.mktemp(suffix='.txt')
        with open(list_file, 'w') as f:
            for frame in frames:
                f.write(f"file '{frame}'\nduration 3\n")
        
        cmd = [
            'ffmpeg', '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-r', '1',
            output_path
        ]
        subprocess.run(cmd, capture_output=True, timeout=60)
        
    except (subprocess.CalledProcessError, FileNotFoundError):
        # ffmpeg不在PATH中，换个方式
        try:
            ffmpeg_paths = [
                r'C:\ffmpeg\bin\ffmpeg.exe',
                r'C:\Program Files\ffmpeg\bin\ffmpeg.exe',
            ]
            ffmpeg = None
            for p in ffmpeg_paths:
                if os.path.exists(p):
                    ffmpeg = p
                    break
            if not ffmpeg:
                raise FileNotFoundError("ffmpeg not found")
            
            list_file = tempfile.mktemp(suffix='.txt')
            with open(list_file, 'w') as f:
                for frame in frames:
                    f.write(f"file '{frame}'\nduration 3\n")
            
            subprocess.run([
                ffmpeg, '-y',
                '-f', 'concat', '-safe', '0',
                '-i', list_file,
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '1',
                output_path
            ], capture_output=True, timeout=60)
            
        except:
            # 实在不行，用Pillow生成GIF
            gif_path = os.path.join(OUTPUT_DIR, f'{hash_id}_成品.gif')
            images = [Image.open(f) for f in frames]
            images[0].save(gif_path, save_all=True, append_images=images[1:], duration=3000, loop=0)
            output_path = gif_path
    
    # 清理临时帧
    for f in frames:
        try:
            os.remove(f)
        except:
            pass
    
    return {'path': output_path, 'frames': len(frames)}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "msg": "用法: python video_maker.py <文案文本或文件路径>"}))
        sys.exit(1)
    
    arg = sys.argv[1]
    if os.path.exists(arg):
        with open(arg, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        text = arg
    
    result = make_video(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
