---
name: xulai-video-downloader
description: 视频下载 — 给链接就下载抖音/B站/YouTube视频，带信息提取
---

# 徐来视频下载器 v2

## 功能
给一个视频链接，自动下载无水印视频 + 提取标题/时长/描述。

## 调用方式
直接发链接，比如：
- "下载这个视频 https://v.douyin.com/xxx"
- "帮我下这个B站视频 https://www.bilibili.com/video/xxx"

## 支持的平台（基于yt-dlp，支持1000+网站）
- 抖音 · B站 · 小红书 · 快手 · YouTube · Twitter/X · Instagram
- 微博 · 视频号 · 西瓜视频 · 腾讯视频 · 爱奇艺

## 输出
- 视频文件：media/videos/<标题>_<id>.(mp4|webm)
- 返回：标题、时长、描述文案

## 依赖
- yt-dlp (已装)
- ffmpeg (部分平台需要合并音视频，建议装)
