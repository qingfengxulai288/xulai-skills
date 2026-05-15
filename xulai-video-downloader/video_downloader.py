"""
徐来视频下载器 v2 - 基于yt-dlp，支持抖音/B站/YouTube/小红书
用法: python video_downloader.py <视频链接>
输出: media/videos/目录
"""
import sys, os, json, re, subprocess, hashlib

WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUTPUT_DIR = os.path.join(WORKSPACE, 'media', 'videos')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def download(url):
    url = url.strip().strip('"').strip("'")
    hash_id = hashlib.md5(url.encode()).hexdigest()[:8]
    
    # 输出模板
    out_template = os.path.join(OUTPUT_DIR, f'%(title).50s_%(id)s.%(ext)s')
    
    try:
        # 第一步：获取视频信息
        info_cmd = ['yt-dlp', '--dump-json', '--no-playlist', url]
        result = subprocess.run(info_cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0:
            return {'ok': False, 'msg': result.stderr[:500]}
        
        info = json.loads(result.stdout)
        
        # 第二步：下载视频
        dl_cmd = ['yt-dlp', '-o', out_template, '--no-playlist', '--no-overwrites', url]
        subprocess.run(dl_cmd, capture_output=True, timeout=120)
        
        # 找到下载的文件
        files = [f for f in os.listdir(OUTPUT_DIR) if hash_id[:4] in f or info.get('id','') in f]
        
        return {
            'ok': True,
            'title': info.get('title', ''),
            'duration': info.get('duration', 0),
            'platform': info.get('extractor', ''),
            'files': files[-3:] if files else [],
            'output_dir': OUTPUT_DIR,
            'description': info.get('description', '')[:2000],
        }
        
    except subprocess.TimeoutExpired:
        return {'ok': False, 'msg': '下载超时'}
    except Exception as e:
        return {'ok': False, 'msg': str(e)}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "msg": "用法: python video_downloader.py <视频链接>"}))
        sys.exit(1)
    result = download(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
