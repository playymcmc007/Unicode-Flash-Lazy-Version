import tkinter as tk
from tkinter import ttk, filedialog, Toplevel, messagebox
import pygame
import pygame.mixer
import os #用于定位文件
import sys #用于确保软件关闭（多加一层保险）和打包ogg文件
from unicodedata2 import name #用于显示字符名称，内置库unicodedata最新版本随python一起更新，得用第三方库，名字没有高亮属于正常现象，无视即可
from unicode_charnames import charname #用于显示字符名称，备用防止报错，unicodedata2没有对特殊字符做处理，遇到就报错
from unidata_blocks import BLOCKS,get_block_by_chr #用于显示区块名称和获取各区块范围，国人做的库
from unicode_block_translations import translate as block_translate #区块名的简体中文译名，unidata_blocks 18.0.0 起拆分出的独立包
import re #用于解析正则表达式
from fontTools.ttLib import TTFont #用于输出字体内支持的文字
from easyfont import getfont  #用于使用NotoSansSC字体
import base64 #用于图标base64解码
from tempfile import NamedTemporaryFile #用于清除图标缓存
from io import BytesIO #用于提前为pygame加载图标
from time import sleep,time #用于重试冷却计时,快闪结束保存视频倒计时
import gc #离线渲染时暂停自动垃圾回收，避免周期性卡顿
from subprocess import run,CalledProcessError,Popen,PIPE #用于合并失败报错，离线渲染用管道直接编码
from cv2 import VideoWriter_fourcc,VideoWriter #用于视频编码，输出
from numpy import frombuffer,uint8,asarray #用于数组变化进行二次处理
from PIL import Image,ImageDraw,ImageFont,features as pil_features #用于离线渲染，不启动pygame直接生成视频
from portable_ffmpeg import get_ffmpeg #用于给视频添加快闪BGM
from tkinterdnd2 import DND_FILES, TkinterDnD #用于快捷拖拽文件

# 以下第三方库需要用 pip 安装：pygame、unicodedata2、unicode_charnames、unidata_blocks、unicode_block_translations、easyfont、portable_ffmpeg、numpy、opencv-python（导入名为 cv2）、tkinterdnd2、fonttools、pillow（导入名为 PIL）
#本程序需要python3.10及以上才可以兼容（3.10以下安装库会失败）
unicode_icon_base64="""AAABAAIAEBAAAAEAIABoBAAAJgAAACAgAAABACAAqBAAAI4EAAAoAAAAEAAAACAAAAABACAAAAAAAAAEAAATCwAAEwsAAAAAAAAAAAAA/1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1ZW//9XV///Vlb//1ZW//9XV///Vlb//1VV//9VVf//VVX//1VV//9XV///V1f//1VV//9VVf//VVX//1ZW//9UVP//Skr//05O//9PT///SUn//1FR//9WVv//VVX//1VV//9UVP//TEz//01N//9TU///VVX//1ZW//9TU///WVn//56e///Ozv//1NT//7Gx//9oaP//UFD//1dX//9UVP//WVn//7Ky//++vv//aGj//1FR//9WVv//UVH//8bG////////4+P//9TU////////6ur//2Zm//9UVP//TEz//5iY/////////f3//3d3//9OTv//Tk7//3R0////////x8f//1BQ//9JSf//h4f///////+pqf//R0f//2Fh///p6f///f3///j4//91df//T0///0tL//+Li////////5GR//9JSf//Vlb//1hY///9/f//xcX//0JC//+srP///////8DA///8/P//dnb//05O//9LS///jIz///////+Rkf//TEz//1VV//9bW////f3//8HB//9eXv///////8TE//+QkP///////3R0//9OTv//S0v//4yM////////kpL//0tL//9VVf//W1v///7+//+6uv//rKz///////9tbf//kpL///////90dP//Tk7//0tL//+MjP///////5GR//9LS///VVX//1xc///39///29v///j4///IyP//QkL//5WV///4+P//cnL//09P//9KSv//jIz///////+Rkf//S0v//1VV//9dXf//8fH////////4+P//cHD//05O//9cXP//b2///1ZW//9VVf//S0v//4uL////////kZH//0tL//9VVf//XV3//+/v////////sLD//05O//9LS///oKD///////9+fv//TU3//1NT//9hYf//fX3//2Ji//9TU///VVX//1ZW//93d///fHz//1xc//9VVf//Tk7//4OD///Ozv//bGz//1BQ//9VVf//U1P//05O//9TU///VVX//1VV//9VVf//T0///05O//9UVP//VVX//1ZW//9QUP//TU3//1FR//9WVv//VVX//1VV//9XV///Vlb//1VV//9VVf//VVX//1ZW//9XV///VVX//1VV//9VVf//Vlb//1ZW//9WVv//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoAAAAIAAAAEAAAAABACAAAAAAAAAQAAATCwAAEwsAAAAAAAAAAAAA/1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9iYv//iYn//5yc//+iov//lpb//3l5//9XV///VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//21t//+AgP//gID//4CA//9fX///VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9oaP//xMT///39/////////////////////////////+3t//+bm///Vlb//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9gYP//9PT//////////////////4qK//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//bGz///Dw//////////////////////////////////////////////////+/v///VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//66u////////////////////////ior//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV///U1P//////////////////4OD//6io//+Xl///ra3//+vr//////////////////+QkP//VVX//1VV//9VVf//VVX//1VV//9nZ///+vr///////////////////////+Kiv//VVX//1VV//9VVf//VVX//1VV//9VVf//dnb//////////////////8jI//9XV///VVX//1VV//9VVf//Xl7//97e/////////////+Li//9VVf//VVX//1VV//9VVf//VVX//7+//////////////////////////////4qK//9VVf//VVX//1VV//9VVf//VVX//1VV//+kpP/////////////7+///Y2P//1VV//9VVf//VVX//1VV//9VVf//g4P//////////////////2ho//9VVf//VVX//1VV//90dP///v7/////////////6Oj/////////////ior//1VV//9VVf//VVX//1VV//9VVf//VVX//7m5/////////////9ra//9VVf//VVX//1VV//9VVf//VVX//1VV//9ZWf///f3/////////////f3///1VV//9VVf//VVX//8/P/////////////9XV///Kyv////////////+Kiv//VVX//1VV//9VVf//VVX//1VV//9VVf//wMD/////////////ysr//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV///19f////////////+Kiv//VVX//1VV//+Cgv//////////////////f3///8rK/////////////4qK//9VVf//VVX//1VV//9VVf//VVX//1VV///AwP/////////////Kyv//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX///X1/////////////4qK//9VVf//Vlb//93d/////////////9DQ//9VVf//z8//////////////ior//1VV//9VVf//VVX//1VV//9VVf//VVX//8DA/////////////8rK//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//9fX/////////////ior//1VV//+Njf//////////////////d3f//1VV///V1f////////////+Kiv//VVX//1VV//9VVf//VVX//1VV//9VVf//wMD/////////////ysr//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV///19f////////////+Kiv//WFj//+bm/////////////8bG//9VVf//VVX//9XV/////////////4qK//9VVf//VVX//1VV//9VVf//VVX//1VV///AwP/////////////Kyv//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX///X1/////////////4qK//+Vlf/////////////8/P//bW3//1VV//9VVf//1dX/////////////ior//1VV//9VVf//VVX//1VV//9VVf//VVX//8DA/////////////8rK//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//9fX/////////////jo7//+jo/////////////7i4//9VVf//VVX//1VV///V1f////////////+Kiv//VVX//1VV//9VVf//VVX//1VV//9VVf//wMD/////////////ysr//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV///19f/////////////Nzf/////////////39///ZGT//1VV//9VVf//VVX//9PT/////////////4qK//9VVf//VVX//1VV//9VVf//VVX//1VV///AwP/////////////Kyv//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX///X1/////////////////////////////6io//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//8DA/////////////8rK//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//9fX////////////////////////u7v//XFz//1VV//9VVf//VVX//1VV//9WVv//eHj//2dn//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//wMD/////////////ysr//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV///19f///////////////////////5eX//9VVf//VVX//1VV//9VVf//VVX//8jI////////+/v//4WF//9VVf//VVX//1VV//9VVf//VVX//1VV///AwP/////////////Kyv//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX///X1///////////////////i4v//Vlb//1VV//9VVf//VVX//1VV//9dXf//////////////////wMD//1VV//9VVf//VVX//1VV//9VVf//VVX//3x8//+Vlf//lZX//4CA//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//jo7//5WV//+Vlf//lZX//3Jy//9VVf//VVX//1VV//9VVf//VVX//1VV///i4v////////////+bm///VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//2Nj//+goP//ior//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV//9VVf//VVX//1VV/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"""
record_var = None
offline_var = None #离线渲染（不启动pygame直接生成视频）
filenamex = None
def get_ogg_path():#打包ogg路径
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "music.ogg")#音乐文件
class EmbeddedIcon: #将图标优化到base64代码里
    def __init__(self, base64_str):
        self.base64_str = base64_str
        self._temp_file = None
    def get_tk(self): #tkinter临时图标
        self._temp_file = NamedTemporaryFile(suffix='.ico', delete=False)
        self._temp_file.write(base64.b64decode(self.base64_str))
        self._temp_file.close()
        return self._temp_file.name   
    def get_pygame(self): #pygame图标
        img_io = BytesIO(base64.b64decode(self.base64_str))
        return pygame.image.load(img_io)    
    def cleanup(self): #清除临时图标文件
        if self._temp_file and os.path.exists(self._temp_file.name):
            os.unlink(self._temp_file.name)
icon = EmbeddedIcon(unicode_icon_base64)# 创建全局图标对象
def get_all_blocks():
    blocks = []
    try:
        all_blocks = BLOCKS #获取Unicode区块信息，unidata_blocks立大功
        for block in all_blocks:
            display_name = block_translate(block.name, 'zh', default=block.name)
            start_hex = f"{block.code_start:04X}"
            end_hex = f"{block.code_end:04X}"
            display_text = f"{display_name} ({start_hex}-{end_hex})"
            blocks.append({
                'display': display_text,'start': start_hex,'end': end_hex,'start_int': block.code_start,'end_int': block.code_end,'name': display_name,'en_name': block.name,'capacity': block.capacity
            })
    except Exception as e:
        print(f"获取区块失败: {e}")
        blocks = [
            {'display': '获取区块失败', 'start': '100000', 'end': '10FFFF', 'start_int': 0x100000, 'end_int': 0x10FFFF, 'name': '获取区块失败', 'en_name': 'Error'},
        ]
    blocks.sort(key=lambda x: x['start_int'])
    return blocks
ALL_BLOCKS = get_all_blocks()
def merge_audio_to_video(video_path, audio_path, output_path, delay_seconds=0): #使用 portable-ffmpeg 将音频合并到视频中（支持延迟）
    if not os.path.exists(audio_path):
        print(f"音频文件 {audio_path} 不存在，跳过合并")
        return False
    try:
        ffmpeg_path, _ = get_ffmpeg()
        print(f"使用 FFmpeg: {ffmpeg_path}")
    except Exception as e:
        print(f"获取 FFmpeg 失败: {e}")
        return False
    if delay_seconds > 0:
        cmd = [
            ffmpeg_path, "-i", video_path, "-i", audio_path,
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-af", f"adelay={delay_seconds*1000}|{delay_seconds*1000}",
            "-c:a", "aac",
            "-map", "0:v:0", "-map", "1:a:0",
            "-shortest", "-y", output_path
        ]
    else:
        cmd = [
            ffmpeg_path, "-i", video_path, "-i", audio_path,
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac",
            "-map", "0:v:0", "-map", "1:a:0",
            "-shortest", "-y", output_path
        ]
    try:
        run(cmd, check=True, capture_output=True)
        print(f"合并成功，生成 {output_path}")
        return True
    except CalledProcessError as e:
        print(f"FFmpeg 合并失败: {e.stderr.decode()}")
        return False
def get_font_name(font_path):
    try:
        font = TTFont(font_path)
        names = font['name']
        for record in names.names: #获取简体中文名称
            if record.nameID == 1 and record.platformID == 3 and record.langID == 0x804:
                result = record.toUnicode()
                print(f"字体：{result}")
                return result
        for record in names.names: #尝试匹配中文
            if record.nameID == 1 and record.platformID == 3 and (record.langID & 0xFF) == 0x04:
                result = record.toUnicode()
                print(f"字体：{result}")
                return result
        for record in names.names: #英文名
            if record.nameID == 1 and record.platformID == 1 and record.langID == 0:
                result = record.toUnicode()
                print(f"字体：{result}")
                return result
        for record in names.names: #英文名
            if record.nameID == 1 and record.platformID == 3 and record.langID == 0x0409:
                result = record.toUnicode()
                print(f"字体：{result}")
                return result
        for record in names.names: #全名
            if record.nameID == 4:
                result = record.toUnicode()
                print(f"字体：{result}")
                return result
        result = os.path.basename(font_path)
        print(f"未找到合适的名称，使用文件名：{result}")
        return result
    except Exception as e:
        print(f"读取字体名称失败：{e}")
        return os.path.basename(font_path)
def get_screen_size():#获取屏幕大小（自动适配屏幕放大选项）
    temp_root = tk.Tk()
    temp_root.withdraw()
    width = temp_root.winfo_screenwidth()
    height = temp_root.winfo_screenheight()
    temp_root.destroy()
    return width, height
def check_overwrite_files(file_list):
    existing = [f for f in file_list if os.path.exists(f)]
    if existing:
        msg = "以下文件已存在，是否覆盖？\n\n" + "\n".join(existing)
        return messagebox.askyesno("文件已存在", msg)
    return True
def start():
    button1.destroy()
    def limit_text_length(text, max_length):#限制字数，防止选中文字太多导致窗口被占满
        if len(text) > max_length:
            text = text[:max_length-3] + "..."
        return text
    def on_block_selected(block_combo, start_entry, end_entry):
        selection = block_combo.get()#选择区块时自动填入起始和结束码位
        if not selection:
            return
        for block in ALL_BLOCKS:
            if block['display'] == selection:
                start_entry.delete(0, tk.END)
                start_entry.insert(0, block['start'])
                end_entry.delete(0, tk.END)
                end_entry.insert(0, block['end'])
                break
    def open_file_dialog():  
        filename = filedialog.askopenfilename(filetypes=[("字体文件", ("*.ttf", "*.TTF", "*.otf",))])
        if filename:
            selected_font_path.append(filename)
            tkb2.config(text=filename)
            print(filename)
    def open_file_dialogs():
        global filenames
        filenames = filedialog.askopenfilenames(filetypes=[("字体文件", ("*.ttf", "*.TTF", "*.otf",))])    
        if filenames: 
            selected_font_paths.extend(filenames)
            tka6.config(text=limit_text_length("已选择字体：" + ", ".join(filenames), 500))
        print(filenames)
    def open_file_dialogx():
        global filenamex
        filenamex = filedialog.askopenfilename(filetypes=[("字体文件", ("*.ttf", "*.TTF", "*.otf",))])
        tkb8.config(text=filenamex)
        print(filenamex)
    def to_print_support_font(): #中转到print_support_font函数
        if not os.path.exists(font_path):
            print(f"警告：字体文件不存在：{font_path}，跳过导出")
            return 
        for font_path in selected_font_path:  
            print_support_font(font_path)
    def to_print_support_fonts(): #中转到print_support_font函数 
        for font_path in selected_font_paths:  
            print_support_fonts(font_path)
        selected_font_paths.clear()
        tka6.config(text="未选择文件")
    def print_support_font(font_path, start=0, end=0x10FFFF):  #一键输出字体内支持的文字
        if not os.path.exists(font_path):
            print(f"警告：字体文件不存在：{font_path}，跳过导出")
            return
        try:
            font = TTFont(font_path)
        except Exception as e:
            messagebox.showerror("错误", f"无法读取字体文件：\n{font_path}\n\n仅支持TTF/OTF格式")
            return
        cmap = font.getBestCmap()  
        supported_chars = set()  
        for code in range(start, end + 1):  
            if code in cmap:  
                if 0xD800 <= code <= 0xDFFF:
                    continue
                supported_chars.add(chr(code))    
        with open('Unicode生成.txt', 'w', encoding='utf-8') as f:  
            for char in sorted(supported_chars):
                f.write(char)
        messagebox.showinfo("完成", "已生成 Unicode生成.txt") 
    def print_support_fonts(font_path, start=0, end=0x10FFFF):  #一键输出选定字体内支持的文字并输出为多个文件
        try:
            font = TTFont(font_path)
        except Exception as e:
            messagebox.showerror("错误", f"无法读取字体文件：\n{font_path}\n\n仅支持ttf/otf格式")
            return
        cmap = font.getBestCmap()    
        supported_chars = set()    
        for code in range(start, end + 1):    
            if code in cmap:    
                if 0xD800 <= code <= 0xDFFF:
                    continue
                supported_chars.add(chr(code))
        filename = f'字符输出_{font_path.rsplit("/", 1)[-1].rsplit(".", 1)[0]}.txt'
        with open(filename, 'w', encoding='utf-8') as out_file:
            out_file.write(font_path + "\n") 
            for char in sorted(supported_chars):    
                out_file.write(char)
        messagebox.showinfo("完成", f"已生成 {filename}")
    def delete_fontfiles(): #删除文件以进行下一轮的生成准备
        text_files = [f for f in os.listdir('.') if f.endswith('.txt') and f.startswith('字符输出')]
        for file in text_files:
            os.remove(file)
        messagebox.showinfo("完成", "已删除所有字体字符文件")
    def write_unicode_file():#写入系统
        gtkb8 = tkb8.get() 
        gtkb9 = tkb9.get()
        try:  
            start = int(gtkb8, 16)  
            end = int(gtkb9, 16)  
            if start > end:  
                messagebox.showerror("错误", "起始码位必须小于或等于结束码位")  
                return 
            filename = os.path.join(os.getcwd(), "Unicode生成.txt")
            with open(filename, "w", encoding="utf-8") as f:  
                for code in range(start, end + 1):  
                    if 0xD800 <= code <= 0xDFFF: 
                        continue  
                    char = chr(code)  
                    f.write(char)
            messagebox.showinfo("完成", "已生成 Unicode生成.txt")
        except ValueError:  
            messagebox.showerror("错误", "请输入有效的十六进制码位")
    def append_playing1():#追加系统
        gtkb8 = tkb8.get() 
        gtkb9 = tkb9.get()
        try:  
            start = int(gtkb8, 16)  
            end = int(gtkb9, 16)  
            if start > end:  
                messagebox.showerror("错误", "起始码位必须小于或等于结束码位")  
                return 
            filename = os.path.join(os.getcwd(), "Unicode生成.txt")
            if not os.path.exists(filename):
                result = messagebox.askyesno("文件不存在", "Unicode生成.txt 不存在，是否创建新文件？")
                if not result:
                    return
                with open(filename, "w", encoding="utf-8") as f:
                    f.write("")
            with open(filename, "a", encoding="utf-8") as f:  
                for code in range(start, end + 1):  
                    if 0xD800 <= code <= 0xDFFF: 
                        continue  
                    char = chr(code)  
                    f.write(char)
            messagebox.showinfo("完成", "已追加字符到 Unicode生成.txt")
        except ValueError:  
            messagebox.showerror("错误", "请输入有效的十六进制码位")
    def append_unicode_write():#追加系统
        if not filenamex or not os.path.exists(filenamex):
            messagebox.showerror("错误", "尚未选择有效的字体文件！\n请先在下半部分选择一个字体文件。")
            return
        gtka11 = tka11.get()
        gtka12 = tka12.get()
        try:  
            start = int(gtka11, 16)  
            end = int(gtka12, 16)  
            if start > end:  
                messagebox.showerror("错误", "起始码位必须小于或等于结束码位！")  
                return
            try:
                filename = f'字符输出_{filenamex.rsplit("/", 1)[-1].rsplit(".", 1)[0]}.txt'
                if not os.path.exists(filename):
                    result = messagebox.askyesno("文件不存在", f"{filename} 不存在，是否创建新文件？")
                    if not result:
                        return
                    mode = "w"
                    with open(filename, mode, encoding="utf-8") as f:
                        f.write(filenamex + "\n")
                else:
                    mode = "a"
                with open(filename, mode, encoding="utf-8") as f:  
                    for code in range(start, end + 1):  
                        if 0xD800 <= code <= 0xDFFF: 
                            continue  
                        char = chr(code)  
                        f.write(char)
            except NameError:
                messagebox.showerror("错误", "尚未选择文件！")   
        except ValueError:  
            messagebox.showerror("错误", "格式错误！")
    def auto_fit_screen():
        screen_width, screen_height = get_screen_size()
        tkbscreena.delete(0, tk.END)
        tkbscreena.insert(0, str(screen_width))
        tkbscreenb.delete(0, tk.END)
        tkbscreenb.insert(0, str(screen_height))
    def fonts(): 
        global tka6, tka11, tka12, tka_block , filenamex, tkb8
        root.withdraw()
        fontsui = Toplevel(root)
        fontsui.title("Unicode快闪懒人版——多字体选项")
        icon_path = icon.get_tk()
        fontsui.iconbitmap(icon_path)
        # fontsui.iconbitmap("favicon.ico")
        fontsui.geometry("850x600")
        frame2 = tk.Frame(fontsui)
        frame2.place(relx=0.5, rely=0.5, anchor="center")
        frame_multi = tk.Frame(frame2, bd=2, relief="groove") # 多字体模式导入多字体
        frame_multi.grid(row=0, column=0, pady=5, sticky="ew")
        tka1 = tk.Label(frame_multi, text="选择多个字体设置")
        tka1.grid(row=0, column=0, columnspan=4)
        tkas = tk.Label(frame_multi, text="一键输出多个字体内的所有字符并在主菜单内通过按钮运行，\n由于部分字体会夹带私用区或重复字符，\n生成后请检查一下重复生成的部分（如数字和字母）和私用区检查，\n如果想要不出现不需要多余的字符，请使用普通的自定义字符范畴。\n在生成文件之前请提前为字体文件用字母或其他方式排序，\n否则很有可能会导致顺序错乱。\n生成字符表示直接覆盖原有文本生成字符\n追加字符表示在原有字符基础上继续追加")
        tkas.grid(row=1, column=0, columnspan=4)
        tka3 = tk.Button(frame_multi, text="选择文件", command=open_file_dialogs)
        tka3.grid(row=2, column=1)
        tka4 = tk.Button(frame_multi, text="一键生成多份字体字符", command=to_print_support_fonts)
        tka4.grid(row=2, column=2)
        tka5 = tk.Button(frame_multi, text="一键删除所有字体字符", command=delete_fontfiles)
        tka5.grid(row=2, column=3)
        tka6 = tk.Label(frame_multi, text="未选择文件", wraplength=400)
        tka6.grid(row=3, column=0, columnspan=4)
        def on_drop_multi(event): #拖拽多字体
            global selected_font_paths
            files = root.tk.splitlist(event.data)
            if not files:
                return
            font_files = [f for f in files if f.lower().endswith(('.ttf', '.otf'))]
            if font_files:
                selected_font_paths.extend(font_files)
                tka6.config(text=limit_text_length("已选择字体：" + ", ".join(selected_font_paths), 500))
                print(f"已通过拖拽添加 {len(font_files)} 个字体文件")
            else:
                messagebox.showwarning("无效文件", "请拖拽 TTF/OTF 字体文件")
        frame_multi.drop_target_register(DND_FILES)
        frame_multi.dnd_bind('<<Drop>>', on_drop_multi)
        frame_single = tk.Frame(frame2, bd=2, relief="groove") # 多字体模式导入单字体
        frame_single.grid(row=1, column=0, pady=5, sticky="ew")
        tka7 = tk.Label(frame_single, text="选择单个字体")
        tka7.grid(row=0, column=0, columnspan=4)
        tka95 = tk.Label(frame_single, text=filenamex if filenamex else "未选择", wraplength=300, anchor="center")
        tka95.grid(row=1, column=0, columnspan=4, sticky="ew", padx=20, pady=2)
        frame_single.columnconfigure(0, weight=1)
        def open_file_dialogx_wrapper():
            open_file_dialogx()
            tka95.config(text=filenamex if filenamex else "未选择")    
        tka8 = tk.Button(frame_single, text="选择文件", command=open_file_dialogx_wrapper)
        tka8.grid(row=2, column=1)
        tka9 = tk.Button(frame_single, text="生成字符文件", command=unicode_write)
        tka9.grid(row=2, column=2)
        tka9_append = tk.Button(frame_single, text="追加字符", command=append_unicode_write, width=10)
        tka9_append.grid(row=2, column=3)
        tka10 = tk.Label(frame_single, text="字符范畴")
        tka10.grid(row=3, column=0)
        tka11 = tk.Entry(frame_single, width=6)
        tka11.grid(row=3, column=1)
        tka12 = tk.Entry(frame_single, width=6)
        tka12.grid(row=3, column=2)
        tka_block_label = tk.Label(frame_single, text="快捷选择区块:")
        tka_block_label.grid(row=4, column=0, columnspan=2, pady=(10,0))
        block_values = [block['display'] for block in ALL_BLOCKS]
        tka_block = ttk.Combobox(frame_single, values=block_values, width=40, state="readonly")
        tka_block.grid(row=4, column=2, columnspan=3, pady=(5,0))
        tka_block.set("请选择Unicode区块")
        def on_block_selected_wrapper(event):
            on_block_selected(tka_block, tka11, tka12)
        tka_block.bind('<<ComboboxSelected>>', on_block_selected_wrapper)
        def on_drop_single(event):# 拖拽单字体
            global filenamex
            files = root.tk.splitlist(event.data)
            if not files:
                return
            file_path = files[0]
            if file_path.lower().endswith(('.ttf', '.otf')):
                filenamex = file_path
                tkb8.config(text=file_path)
                tka95.config(text=file_path)
                print(f"已通过拖拽选择单个字体：{file_path}")
            elif file_path.lower().endswith('.txt'):
                if not filenamex:
                    messagebox.showwarning("提示", "请先选择或拖拽一个字体文件，再拖拽文本文件来更新字符集。")
                    return
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    font_basename = os.path.splitext(os.path.basename(filenamex))[0]
                    output_file = f'字符输出_{font_basename}.txt'
                    with open(output_file, 'w', encoding='utf-8') as out_f:
                        out_f.write(filenamex + "\n")
                        out_f.write(content)
                    print(f"已通过拖拽更新字体字符文件：{output_file}")
                    messagebox.showinfo("完成", f"已将 {file_path} 的内容写入 {output_file}")
                except Exception as e:
                    messagebox.showerror("错误", f"处理文本文件失败：{e}")
            else:
                messagebox.showwarning("无效文件", "请拖拽 TTF/OTF 字体文件或 TXT 文本文件")   
        frame_single.drop_target_register(DND_FILES)
        frame_single.dnd_bind('<<Drop>>', on_drop_single)        
        fontsui.protocol("WM_DELETE_WINDOW", lambda: (root.deiconify(), fontsui.destroy())) 
        fontsui.mainloop()
    frame = tk.Frame(root)
    global tkb2, tkb4, tkb6, tkb8, tkb9, tkb11, tkb13, tkbscreena, tkbscreenb, tkb_block
    frame.place(relx=0.5, rely=0.5, anchor="center")  
    tkb0 = tk.Label(frame, text="设置选项")  
    tkb0.grid(row=0, column=2, columnspan=4)   
    tkb05 = tk.Label(frame, text="显示字体为NotoSansSC，白背景，文字大小占屏幕一半，\n帧数为1，无预留时间，分辨率800x600\n生成字符表示直接覆盖原有文本生成字符\n追加字符表示在原有字符基础上继续追加")
    tkb05.grid(row=1, column=2, columnspan=4)
    tkb1 = tk.Label(frame, text="选择字体：")  
    tkb1.grid(row=2, column=1, sticky="e") 
    tkb2 = tk.Button(frame, text="选择文件", command=open_file_dialog)  
    tkb2.grid(row=2, column=2)
    tkb25 = tk.Button(frame, text="一键导入支持字符", command=to_print_support_font)
    tkb25.grid(row=2, column=3)
    tkb3 = tk.Label(frame, text="选择背景色：")  
    tkb3.grid(row=3, column=1, sticky="e")
    tkb4 = tk.Entry(frame, width=7)
    tkb4.grid(row=3, column=2)
    tkbscreen1 = tk.Label(frame, text="屏幕分辨率：")
    tkbscreen1.grid(row=4, column=1)
    tkbscreena = tk.Entry(frame, width=4)
    tkbscreena.grid(row=4, column=2)
    tkbscreenb = tk.Entry(frame, width=4)
    tkbscreenb.grid(row=4, column=3)
    tkbscreenc = tk.Button(frame, text="自动适配全屏", command=auto_fit_screen, width=10)
    tkbscreenc.grid(row=4, column=4, padx=(5,0))
    tkb5 = tk.Label(frame, text="文字大小：")  
    tkb5.grid(row=5, column=1, sticky="e")
    tkb6 = tk.Entry(frame, width=6)  
    tkb6.grid(row=5, column=2)
    tkb7 = tk.Label(frame, text="字符范畴：")  
    tkb7.grid(row=6, column=1, sticky="e")
    tkb8 = tk.Entry(frame, width=6)  
    tkb8.grid(row=6, column=2)
    tkb9 = tk.Entry(frame, width=6)  
    tkb9.grid(row=6, column=3)
    tkb_write = tk.Button(frame, text="生成字符", command=write_unicode_file, width=8)
    tkb_write.grid(row=6, column=4)
    tkb_append = tk.Button(frame, text="追加字符", command=append_playing1, width=8)
    tkb_append.grid(row=6, column=5)
    tkb_block_label = tk.Label(frame, text="快捷选择区块:")
    tkb_block_label.grid(row=7, column=0, columnspan=2, pady=(10,0), sticky="e")
    block_values = [block['display'] for block in ALL_BLOCKS]
    tkb_block = ttk.Combobox(frame, values=block_values, width=40, state="readonly")
    tkb_block.grid(row=7, column=2, columnspan=5, pady=(5,10))
    tkb_block.set("请选择Unicode区块")
    def on_block_selected_main(event):
        on_block_selected(tkb_block, tkb8, tkb9)
    tkb_block.bind('<<ComboboxSelected>>', on_block_selected_main)
    tkb10 = tk.Label(frame, text="帧数：")  
    tkb10.grid(row=8, column=1, sticky="e")
    tkb11 = tk.Entry(frame, width=6)  
    tkb11.grid(row=8, column=2)
    tkb12 = tk.Label(frame, text="预留时间：")
    tkb12.grid(row=9, column=1, sticky="e")
    tkb13 = tk.Entry(frame, width=3)
    tkb13.grid(row=9, column=2)
    global record_var
    record_var = tk.BooleanVar(value=False)
    tkb_record_check = tk.Checkbutton(frame, text="启用录制", variable=record_var)
    tkb_record_check.grid(row=9, column=3, padx=(5,0), sticky="w")
    global offline_var
    offline_var = tk.BooleanVar(value=False)
    tkb_offline_check = tk.Checkbutton(frame, text="离线渲染（不启动 pygame，直接生成视频）", variable=offline_var)
    tkb_offline_check.grid(row=10, column=2, columnspan=4, pady=(10, 0))
    tkb_offline_hint = tk.Label(frame, text="勾选后点击「开始」将跳过动画播放和实时录制，直接渲染并合成带 BGM 的 MP4 视频", fg="#666666")
    tkb_offline_hint.grid(row=11, column=2, columnspan=4)
    tkb14 = tk.Button(frame, text="开始（单字体模式）", command=playing1)  
    tkb14.grid(row=12, column=2)
    tkb15 = tk.Button(frame, text="开始（多字体模式）", command=playing2)  
    tkb15.grid(row=12, column=3)
    tkb16 = tk.Button(frame, text="多字体选项", command=fonts)
    tkb16.grid(row=12, column=4)
    def on_drop_text(event):
        files = root.tk.splitlist(event.data)
        if not files:
            return
        file_path = files[0]
        if file_path.lower().endswith('.txt'):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                with open('Unicode生成.txt', 'w', encoding='utf-8') as out_f:
                    out_f.write(content)
                print(f"已通过拖拽导入字符文件：{file_path}，共 {len(content)} 个字符")
                messagebox.showinfo("导入成功", f"已从 {file_path} 导入 {len(content)} 个字符到 Unicode生成.txt")
            except Exception as e:
                print(f"读取文本文件失败：{e}")
                messagebox.showerror("错误", f"读取文件失败：{e}")
        else:
            messagebox.showwarning("无效文件", "请拖拽 .txt 文本文件")
    root.drop_target_register(DND_FILES)
    root.dnd_bind('<<Drop>>', on_drop_text)
    def on_drop_font(event):
        global selected_font_path
        files = root.tk.splitlist(event.data)
        if not files:
            return
        file_path = files[0]
        if file_path.lower().endswith(('.ttf', '.otf')):
            tkb2.config(text=file_path)
            selected_font_path.clear()
            selected_font_path.append(file_path)
            print(f"已通过拖拽选择字体：{file_path}")
        else:
            messagebox.showwarning("无效文件", "请拖拽 TTF/OTF 字体文件")
    tkb2.drop_target_register(DND_FILES)
    tkb2.dnd_bind('<<Drop>>', on_drop_font)
def unicode_write():#覆盖系统
    if not filenamex or not os.path.exists(filenamex):
        messagebox.showerror("错误", "尚未选择有效的字体文件！\n请先在下半部分选择一个字体文件。")
        return
    gtka11 = tka11.get()
    gtka12 = tka12.get()
    try:  
        start = int(gtka11, 16)  
        end = int(gtka12, 16)  
        if start > end:  
            messagebox.showerror("错误", "起始码位必须小于或等于结束码位！")  
            return
        try:
            filename = f'字符输出_{filenamex.rsplit("/", 1)[-1].rsplit(".", 1)[0]}.txt'
            with open(filename, "w", encoding="utf-8") as f:  
                f.write(filenamex + "\n") 
                for code in range(start, end + 1):  
                    if 0xD800 <= code <= 0xDFFF: 
                        continue  
                    char = chr(code)  
                    f.write(char)
            messagebox.showinfo("完成", f"已生成文件 {filename}")
        except NameError:
            messagebox.showerror("错误", "尚未选择文件！")   
    except ValueError:  
        messagebox.showerror("错误", "格式错误！")
# ==================== 离线渲染：不启动 pygame，直接生成视频 ====================
_OFFLINE_PATTERN_RESERVED = re.compile(r'<reserved-[0-9A-Fa-f]*>') #字符名库内“未定义”的格式
_OFFLINE_PATTERN_NONCHAR = re.compile(r'<noncharacter-[0-9A-Fa-f]*>') #字符名库内“不是符号”的格式
def _offline_print(*args): #控制台编码不支持某些字符时不影响渲染
    try:
        print(*args)
    except Exception:
        pass
def _pil_layout_engine(): #有 RAQM 时优先使用（排版更接近 pygame），没有则退回基础排版
    try:
        if pil_features.check("raqm"):
            return ImageFont.Layout.RAQM
    except Exception:
        pass
    return ImageFont.Layout.BASIC
def _load_pil_font(font_path, size): #加载 Pillow 字体，失败时退回 NotoSansSC
    size = max(1, int(size))
    engine = _pil_layout_engine()
    if font_path:
        try:
            font_path = os.fspath(font_path) #easyfont 返回的是 Path，Pillow 需要字符串
        except TypeError:
            font_path = None
    if font_path and os.path.exists(font_path):
        try:
            return ImageFont.truetype(font_path, size, layout_engine=engine)
        except Exception as e:
            _offline_print(f"离线渲染：加载字体失败（{font_path}）：{e}，改用默认字体")
    return ImageFont.truetype(os.fspath(getfont()), size, layout_engine=engine)
def _offline_settings(): #读取界面设置，颜色非法时返回 None
    gtkb4 = tkb4.get().strip()
    gtkb6 = tkb6.get().strip()
    gtkb11 = tkb11.get().strip()
    gtkb13 = tkb13.get().strip()
    gtkbscreena = tkbscreena.get().strip()
    gtkbscreenb = tkbscreenb.get().strip()
    width, height = 800, 600
    try:
        if gtkbscreena:
            width = int(gtkbscreena)
        if gtkbscreenb:
            height = int(gtkbscreenb)
    except ValueError:
        width, height = 800, 600
    if width <= 0 or height <= 0:
        width, height = 800, 600
    hex_color = (gtkb4 if gtkb4 else "#FFFFFF").lstrip('#')
    if len(hex_color) != 6:
        messagebox.showerror("错误", "颜色代码必须是6个16进制字符")
        return None
    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
    except ValueError:
        messagebox.showerror("错误", "颜色代码必须是6个16进制字符")
        return None
    font_size = int(float(min(width / 2, height / 2)))
    if gtkb6:
        try:
            value = int(float(gtkb6))
            if value > 0:
                font_size = value
        except ValueError:
            pass
    program_fps = 1
    try:
        program_fps = int(gtkb11)
        if program_fps <= 0:
            program_fps = 1
    except ValueError:
        program_fps = 1
    try:
        countdown = int(gtkb13) if gtkb13 else -1
    except ValueError:
        countdown = -1
    return {
        'width': width,
        'height': height,
        'bg': (r, g, b),
        'font_size': font_size,
        'frames_per_update': max(1, int(60 / max(1, program_fps))),
        'countdown': countdown,
    }
def _format_eta(seconds): #把剩余秒数格式化为 天/时/分/秒
    try:
        seconds = max(0, int(seconds))
    except (TypeError, ValueError):
        return "--"
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    if days > 0:
        return f"{days}天 {hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
class OfflineRenderProgress: #离线渲染进度窗口（纯 tkinter，不使用 pygame）
    def __init__(self, parent, title, total):
        self.cancelled = False
        self.save_requested = False
        self.total = max(1, int(total))
        self.samples = [] #(时间, 已渲染字符数)，用于计算最近速度
        self.speed = 0.0
        self.last_ui_time = 0.0
        self.win = Toplevel(parent)
        self.win.title(title)
        self.win.resizable(False, False)
        self.win.protocol("WM_DELETE_WINDOW", self.cancel)
        frame = tk.Frame(self.win, padx=12, pady=10)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="正在直接生成视频（不启动 pygame，不实时播放）…").pack(anchor="w")
        self.bar = ttk.Progressbar(frame, length=380, maximum=100, mode="determinate")
        self.bar.pack(fill="x", pady=(8, 6))
        self.status = tk.Label(frame, text=f"0/{self.total}", anchor="w")
        self.status.pack(fill="x")
        self.speed_label = tk.Label(frame, text="速度：--    剩余：--", anchor="w", fg="#555555")
        self.speed_label.pack(fill="x")
        btn_frame = tk.Frame(frame)
        btn_frame.pack(anchor="e", pady=(8, 0))
        self.save_btn = tk.Button(btn_frame, text="保存并停止", width=10, command=self.save_and_stop)
        self.save_btn.pack(side="left", padx=(0, 6))
        self.cancel_btn = tk.Button(btn_frame, text="取消", width=8, command=self.cancel)
        self.cancel_btn.pack(side="left")
        self.win.update()
    def start(self): #进入字符渲染阶段，重置速度采样
        self.samples = []
        self.speed = 0.0
        self.last_ui_time = 0.0
        self.speed_label.config(text="速度：计算中…    剩余：--")
        self.win.update()
    def save_and_stop(self): #停止继续渲染，保留已写入的视频
        if self.cancelled or self.save_requested:
            return
        self.save_requested = True
        self.save_btn.config(state="disabled")
        self.cancel_btn.config(state="disabled")
        self.set_status("正在保存已渲染部分…")
    def cancel(self):
        self.cancelled = True
        self.set_status("正在取消…")
    def update(self, index, detail=""):
        if self.cancelled:
            return
        index = min(index, self.total)
        now = time()
        self.samples.append((now, index))
        while len(self.samples) > 1 and now - self.samples[0][0] > 3.0: #只保留最近 3 秒，速度更贴近当前
            self.samples.pop(0)
        if len(self.samples) >= 2:
            t0, i0 = self.samples[0]
            dt = now - t0
            if dt > 0:
                self.speed = (index - i0) / dt
        self.bar['value'] = index * 100.0 / self.total
        text = f"{index}/{self.total}"
        if detail:
            text += f"  {detail}"
        self.status.config(text=text)
        if now - self.last_ui_time >= 0.2: #速度文本每 0.2 秒刷新一次，避免频繁重绘
            speed_text = f"{self.speed:.1f}" if self.speed > 0 else "--"
            eta = _format_eta((self.total - index) / self.speed) if self.speed > 0 else "--"
            self.speed_label.config(text=f"速度：{speed_text} 字符/秒    剩余：{eta}")
            self.last_ui_time = now
        self.win.update()
    def set_status(self, text):
        self.status.config(text=text)
        self.speed_label.config(text="")
        self.win.update()
    def close(self):
        try:
            self.win.destroy()
        except Exception:
            pass
def _offline_char_info(char): #返回 (字符名, 区块中文名)，未定义字符返回 None
    try:
        try:
            char_name = name(char)
        except ValueError:
            char_name = charname(char)
    except Exception:
        return None
    if _OFFLINE_PATTERN_RESERVED.match(char_name) or _OFFLINE_PATTERN_NONCHAR.match(char_name):
        return None
    try:
        block_name = block_translate(get_block_by_chr(char).name, 'zh', default=get_block_by_chr(char).name)
    except Exception:
        return None
    return char_name, block_name
def _offline_render(cases, total_chars, out_mp4, settings, title, info_x, spacing_factor): #离线渲染核心：Pillow 画帧 + ffmpeg 管道直接编码
    width = settings['width']
    height = settings['height']
    bg = settings['bg']
    font_size = settings['font_size']
    frames_per_update = settings['frames_per_update']
    countdown = settings['countdown']
    input_fps = 60.0 / frames_per_update #每字符只写 1 帧，由 ffmpeg 的 fps 滤镜复制成 60fps
    countdown_frames = max(1, int(round(input_fps))) #倒计时每个数字 1 秒
    tail_frames = max(1, int(round(5 * input_fps))) #结尾空白 5 秒
    default_font_path = getfont()
    countdown_font = _load_pil_font(default_font_path, font_size)
    info_font = _load_pil_font(default_font_path, max(1, int(width / 35)))
    info_height = sum(info_font.getmetrics())
    blank = Image.new("RGB", (width, height), bg)
    progress = OfflineRenderProgress(root, title, total_chars)
    ogg_path = get_ogg_path()
    has_audio = os.path.exists(ogg_path)
    delay = countdown + 1 if countdown >= 0 else 0
    try:
        ffmpeg_path, _ = get_ffmpeg()
    except Exception as e:
        progress.close()
        messagebox.showerror("错误", f"获取 FFmpeg 失败：\n{e}")
        return False
    cmd = [
        ffmpeg_path, "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{width}x{height}", "-r", f"{input_fps:.6f}", "-i", "-",
    ]
    if has_audio:
        cmd += ["-stream_loop", "-1", "-i", ogg_path] #BGM 循环播放，直到视频结束
    cmd += ["-vf", "fps=60", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-map", "0:v:0", "-map", "1:a:0"]
        if delay > 0:
            cmd += ["-af", f"adelay={delay * 1000}|{delay * 1000}"]
        cmd += ["-c:a", "aac", "-shortest"]
    cmd += ["-y", out_mp4]
    err_log = out_mp4 + ".ffmpeg.log"
    err_file = None
    try:
        err_file = open(err_log, "wb")
        proc = Popen(cmd, stdin=PIPE, stderr=err_file, bufsize=10 ** 8)
    except Exception as e:
        if err_file is not None:
            err_file.close()
        try:
            os.remove(err_log)
        except OSError:
            pass
        progress.close()
        messagebox.showerror("错误", f"无法启动 FFmpeg：\n{e}")
        return False
    root.withdraw()
    gc_was_enabled = gc.isenabled()
    gc_old_threshold = gc.get_threshold()
    gc.disable() #渲染期间暂停自动 GC，避免每隔几十个字符卡一下
    font_cache = {}
    def get_char_font(path):
        key = (path, font_size)
        if key not in font_cache:
            font_cache[key] = _load_pil_font(path, font_size)
        return font_cache[key]
    def write_image(image, times=1): #写一帧原始 BGR 数据，times 为重复次数
        frame = asarray(image, dtype=uint8)[:, :, ::-1].copy()
        data = frame.tobytes()
        for _ in range(times):
            proc.stdin.write(data)
    cancelled = False
    save_requested = False
    render_error = None
    try:
        for number in range(countdown, -1, -1): #倒计时
            if progress.cancelled:
                cancelled = True
                break
            if progress.save_requested:
                save_requested = True
                break
            image = blank.copy()
            draw = ImageDraw.Draw(image)
            draw.text((width // 2, height // 2), str(number), font=countdown_font, fill=(0, 0, 0), anchor="mm")
            write_image(image, countdown_frames)
            progress.update(0, f"倒计时 {number}")
        if not cancelled:
            progress.start() #开始字符阶段，重置速度/剩余时间
            for char, font_path, display_name, index in cases: #逐字符渲染
                if progress.cancelled:
                    cancelled = True
                    break
                if progress.save_requested: #用户点了“保存并停止”，不再渲染后续字符
                    save_requested = True
                    break
                info = _offline_char_info(char)
                if info is None:
                    continue
                char_name, block_name = info
                text_code = f"U+{ord(char):04X}"
                if index % 100 == 0 or index == total_chars: #每 100 个字符打印一次，避免控制台输出拖慢进度
                    _offline_print(f"{index}/{total_chars} {text_code} {char_name} {block_name}")
                image = blank.copy()
                draw = ImageDraw.Draw(image)
                try:
                    draw.text((width // 2, height // 2), char, font=get_char_font(font_path), fill=(0, 0, 0), anchor="mm")
                except Exception as e:
                    _offline_print(f"离线渲染：绘制 {text_code} 失败：{e}")
                    continue
                y_top = 10 #左上角：字体和十进制码位
                for item in (f"字体: {display_name}", f"十进制: {ord(char)}"):
                    draw.text((10, y_top), item, font=info_font, fill=(0, 0, 0), anchor="la")
                    y_top += info_height + 2
                draw.text((width - 10, 10), f"{index}/{total_chars}", font=info_font, fill=(0, 0, 0), anchor="ra") #右上角：总进度
                info_items = [(text_code, info_font), (char_name, info_font), (block_name, info_font)] #左下角：码位、字符名、区块
                spacing = int(info_height * spacing_factor)
                y = height
                for item, item_font in reversed(info_items):
                    draw.text((info_x, y), item, font=item_font, fill=(0, 0, 0), anchor="ld")
                    y -= info_height + spacing #按 pygame 的 rect.top 行距上移，避免文字重叠
                write_image(image)
                if index % 5 == 0 or index == total_chars: #每 5 个字符刷新一次进度，减少 Tk 事件开销
                    progress.update(index, text_code)
        if not cancelled and not save_requested: #正常完成才追加结尾 5 秒空白；保存时在当前字符处截断
            write_image(blank, tail_frames)
        if not cancelled:
            if save_requested:
                progress.set_status("正在保存已渲染部分…")
            else:
                progress.update(total_chars, "正在编码…")
        try:
            proc.stdin.close()
        except Exception:
            pass
        #等待 FFmpeg 编码完成，期间保持进度窗口响应并支持取消
        while proc.poll() is None:
            if progress.cancelled:
                cancelled = True
                proc.terminate()
                break
            progress.win.update()
            sleep(0.05)
        if proc.poll() is None:
            try:
                proc.wait(timeout=10)
            except Exception:
                proc.kill()
                proc.wait()
    except BrokenPipeError:
        render_error = "FFmpeg 进程提前退出（管道已断开）"
    except Exception as e:
        render_error = e
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
        if proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
                proc.wait()
        if err_file is not None:
            err_file.close()
        progress.close()
        if gc_was_enabled:
            gc.enable()
        gc.set_threshold(*gc_old_threshold)
    if render_error is None and not cancelled and proc.returncode not in (0, None):
        try:
            with open(err_log, "r", encoding="utf-8", errors="replace") as f:
                err_text = f.read().strip()
        except OSError:
            err_text = ""
        render_error = f"FFmpeg 编码失败（返回码 {proc.returncode}）\n{err_text[-2000:]}"
    try:
        os.remove(err_log)
    except OSError:
        pass
    if render_error is not None:
        try:
            os.remove(out_mp4)
        except OSError:
            pass
        root.deiconify()
        _offline_print(f"离线渲染失败：{render_error}")
        messagebox.showerror("错误", f"离线渲染失败：\n{render_error}")
        return False
    if cancelled:
        try:
            os.remove(out_mp4)
        except OSError:
            pass
        root.deiconify()
        _offline_print("离线渲染已取消")
        return False
    if not os.path.exists(out_mp4):
        root.deiconify()
        messagebox.showerror("错误", "FFmpeg 未生成输出文件，请检查 FFmpeg 是否可用。")
        return False
    if save_requested:
        _offline_print(f"已保存已渲染部分：{out_mp4}")
        messagebox.showinfo("已保存", f"已停止渲染并保存已完成的部分：\n{out_mp4}")
        return True
    _offline_print(f"离线渲染完成，视频已保存为 {out_mp4}")
    messagebox.showinfo("完成", f"离线渲染完成：\n{out_mp4}")
    return True
def offline_single(): #单字体模式：不启动 pygame，直接生成视频
    out_mp4 = "unicode_flash_with_audio.mp4"
    if not check_overwrite_files([out_mp4]):
        return
    gtkb2 = tkb2["text"]
    try:
        with open('Unicode生成.txt', 'r', encoding='utf-8') as file:
            characters = list(file.read())
    except FileNotFoundError:
        messagebox.showerror("错误", "Unicode生成.txt 不存在！\n请先使用「生成字符」或「追加字符」按钮创建文件。")
        return
    if not characters:
        messagebox.showerror("错误", "Unicode生成.txt 是空的，请先生成字符。")
        return
    settings = _offline_settings()
    if settings is None:
        return
    font_path = None
    font_display_name = "默认字体"
    if gtkb2 != '选择文件' and gtkb2.strip():
        if os.path.exists(gtkb2):
            font_path = gtkb2
            font_display_name = get_font_name(font_path)
        else:
            _offline_print(f"警告：字体文件不存在：{gtkb2}，将使用默认字体")
    def cases():
        for index, char in enumerate(characters, 1):
            yield char, font_path, font_display_name, index
    if _offline_render(cases(), len(characters), out_mp4, settings, "离线渲染（单字体模式）", 10, -0.3):
        root.destroy()
def offline_multi(): #多字体模式：不启动 pygame，直接生成视频
    out_mp4 = "unicode_flash_multi_with_audio.mp4"
    if not check_overwrite_files([out_mp4]):
        return
    text_files = [f for f in os.listdir('.') if f.endswith('.txt') and f.startswith('字符输出')]
    if not text_files:
        messagebox.showerror("错误", "没有找到字符文件！\n请先使用「生成字符文件」按钮创建文件。")
        return
    font_paths = []
    characters = {}
    font_names = {}
    total_chars = 0
    invalid_files = []
    for text_file in text_files:
        with open(text_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        if len(lines) >= 2:
            font_path = lines[0].strip()
            if not os.path.exists(font_path):
                invalid_files.append(f"{text_file} (字体文件不存在: {font_path})")
                _offline_print(f"警告：字体文件不存在：{font_path}，已跳过")
                continue
            chars_str = lines[1].strip()
            font_paths.append(font_path)
            characters[font_path] = chars_str
            font_names[font_path] = get_font_name(font_path)
            total_chars += len(chars_str)
        else:
            invalid_files.append(text_file)
            _offline_print(f"警告：文件 {text_file} 内容不完整，已跳过")
    if not font_paths or total_chars <= 0:
        messagebox.showerror("错误", "所有字体字符文件均无效或为空。\n请使用「多字体选项」重新生成字符文件。")
        return
    if invalid_files:
        msg = f"以下 {len(invalid_files)} 个字符文件无效，已跳过：\n\n" + "\n".join(invalid_files)
        msg += "\n\n请检查这些文件是否包含字体路径和字符序列。"
        messagebox.showwarning("文件跳过", msg)
    settings = _offline_settings()
    if settings is None:
        return
    def cases():
        index = 0
        for font_path in font_paths:
            for char in characters[font_path]:
                index += 1
                yield char, font_path, font_names[font_path], index
    if _offline_render(cases(), total_chars, out_mp4, settings, "离线渲染（多字体模式）", 30, -0.1):
        root.destroy()
def playing1():#单字体模式
    if offline_var is not None and offline_var.get(): #离线渲染优先：不启动 pygame，直接生成视频
        offline_single()
        return
    recording = record_var is not None and record_var.get()
    if recording:
        out_video_check = "unicode_flash.avi"
        out_audio_merged_check = "unicode_flash_with_audio.mp4"
        if not check_overwrite_files([out_video_check, out_audio_merged_check]):
            return  # 取消视频文件覆盖
    gtkb2 = tkb2["text"]
    gtkb4 = tkb4.get()  
    gtkb6 = tkb6.get()  
    gtkb11 = tkb11.get()
    gtkb13 = tkb13.get()
    gtkbscreenb = tkbscreenb.get()
    gtkbscreena = tkbscreena.get() 
    try:
        with open('Unicode生成.txt', 'r', encoding='utf-8') as file:  
            characters = list(file.read())
    except FileNotFoundError:
        messagebox.showerror("错误", "Unicode生成.txt 不存在！\n请先使用「生成字符」或「追加字符」按钮创建文件。")
        return
    total_chars = len(characters)
    def hex_to_rgb(hex_color):  
        try:
            hex_color = hex_color.lstrip('#') 
            r = int(hex_color[0:2], 16)  
            g = int(hex_color[2:4], 16)  
            b = int(hex_color[4:6], 16)  
            return r, g, b
        except ValueError:
            messagebox.showerror("错误", "颜色代码必须是6个16进制字符")
            sys.exit()
    root.destroy() 
    pygame.init()  
    pygame.mixer.init()
    ogg_path = get_ogg_path()
    pygame.mixer.music.load(ogg_path)  
    pygame.display.set_icon(icon.get_pygame()) 
    clock = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    try:
        if gtkb13:
            countdown = int(gtkb13)
        else:
            countdown = -1
    except ValueError:
        countdown = -1
    countdown_initial = countdown # 保存初始倒计时值用于音频延迟
    char_index = 0  
    width = 800  
    height = 600
    try:
        if gtkbscreena:
            width = int(gtkbscreena)
        if gtkbscreenb:
            height = int(gtkbscreenb)
    except ValueError:
        width = 800
        height = 600
    screen = pygame.display.set_mode((width, height)) 
    pygame.display.set_caption("Unicode快闪懒人版")
    font_path = None
    if gtkb2 != '选择文件' and gtkb2.strip():
        if os.path.exists(gtkb2):
            font_path = gtkb2
            font_display_name = get_font_name(font_path)
        else:
            print(f"警告：字体文件不存在：{gtkb2}，将使用默认字体")
            font_path = None
            font_display_name = "默认字体"
    else:
        font_display_name = "默认字体"
    font_size = int(float(min(width/2, height/2)))
    if gtkb6:
        try:  
            font_size = int(float(gtkb6)) 
            if font_size <= 0:
                font_size = int(float(min(width/2, height/2))) 
        except ValueError:  
            pass
    default_font = getfont() #改用NotoSansSC字体
    font = pygame.font.Font(default_font, font_size)
    hex_color = "#FFFFFF" if not gtkb4 else gtkb4
    r, g, b = hex_to_rgb(hex_color)
    info_font_size = int(width/35)
    font2 = pygame.font.Font(default_font, info_font_size)
    font3 = pygame.font.Font(default_font, info_font_size) 
    font4 = pygame.font.Font(default_font, info_font_size)
    if recording:
        program_fps = 1
        try:
            program_fps = int(gtkb11)
            if program_fps <= 0:
                program_fps = 1
        except ValueError:
            pass
        record_fps = 60
        frames_per_update = max(1, int(record_fps / max(1, program_fps)))
        out_video = "unicode_flash.avi"
        fourcc = VideoWriter_fourcc(*'MJPG')
        video_writer = VideoWriter(out_video, fourcc, record_fps, (width, height))
        if not video_writer.isOpened():
            print("错误：视频写入器初始化失败，请尝试安装合适的编码器或更换编码。")
            pygame.quit()
            sys.exit(1)
    else:
        video_writer = None
        record_fps = 60
    while countdown > -1: #倒计时
        screen.fill((r, g, b))
        text = str(countdown)
        text_surface1 = font.render(text, True, (0, 0, 0))
        text_rect1 = text_surface1.get_rect(center=(width // 2, height // 2))
        screen.blit(text_surface1, text_rect1)
        pygame.display.flip()
        if recording and video_writer: # 录制倒计时帧（60帧）
            raw = pygame.image.tostring(screen, 'RGB')
            frame = frombuffer(raw, dtype=uint8).reshape((height, width, 3))
            frame_bgr = frame[..., ::-1].copy()
            start_time = time()
            for _ in range(record_fps):
                video_writer.write(frame_bgr)
            elapsed = time() - start_time
            if elapsed < 1.0:
                sleep(1.0 - elapsed)
        else:
            sleep(1.0)
        countdown -= 1
        text_code = ""
        text2 = ""
    pygame.mixer.music.play()
    running = True
    all_done = False
    end_start_time = 0  
    while running:
        if char_index >= total_chars:
            if not all_done:
                all_done = True
                end_start_time = time()
            if time() - end_start_time >= 5:
                running = False
                continue   # 跳过本次循环剩余绘制
        for event in pygame.event.get():  
            if event.type == pygame.QUIT:  
                running = False
        hex_color = "#FFFFFF"
        if gtkb4:
            hex_color = gtkb4 
        r, g, b = hex_to_rgb(hex_color)  
        screen.fill((r, g, b))
        pattern1 = re.compile(r'<reserved-[0-9A-Fa-f]*>') #字符名库内“未定义”的格式
        pattern2 = re.compile(r'<noncharacter-[0-9A-Fa-f]*>') #字符名库内“不是符号”的格式
        if char_index < total_chars:    
            if font_path:
                font = pygame.font.Font(font_path, font_size)
            else:
                font = pygame.font.Font(default_font, font_size)
            text = characters[char_index]  
            char_index += 1
            print(text)
            text_code = f"U+{hex(ord(text))[2:].upper().zfill(4)}" #字符转16进制格式，0x替换为U+
            print(text_code)
            try:
                text2 = name(text) #显示字符名字
            except ValueError:
                text2 = charname(text) #备用显示字符名字
            print(text2)
            if pattern1.match(text2) or pattern2.match(text2):
                continue  # 检测到字符名字为库内未定义或不是符号的格式则跳过
            try:
                text3 = get_block_by_chr(text)
                print(block_translate(text3.name, 'zh', default=text3.name)) #显示字符所在的区块中文译名
            except AttributeError:
                continue #检测到未定义的区块跳过
        else:   
            text = None
            text_code = None
            text2 = None
            text3 = None
        try:
            text_surface1 = font.render(text, True, (0, 0, 0)) 
        except pygame.error:
            text_surface1 = font.render("", True, (0, 0, 0))  #给零宽字符一点尊严（指啥也不放）
        except ValueError:
            continue #防止输出U+0000导致崩溃
        if text:
            text_rect1 = text_surface1.get_rect(center=(width // 2, height // 2))
            screen.blit(text_surface1, text_rect1) 
        if text is not None: #左上角：字体和十进制码位
            top_left_items = [
                f"字体: {font_display_name}",
                f"十进制: {ord(text)}"
            ]
            y_top = 10
            for item in top_left_items:
                surf = font2.render(item, True, (0, 0, 0))
                rect = surf.get_rect(topleft=(10, y_top))
                screen.blit(surf, rect)
                y_top += surf.get_height() + 2
        if text is not None:  #右上角：总进度
            progress_str = f"{char_index}/{total_chars}"
            surf = font2.render(progress_str, True, (0, 0, 0))
            rect = surf.get_rect(topright=(width - 10, 10))
            screen.blit(surf, rect)
        font_height = font2.get_height() #左下角：Unicode码位、字符名、所属区块
        spacing_factor = -0.3
        margin_factor = 0.0
        spacing = int(font_height * spacing_factor)
        margin_bottom = int(font_height * margin_factor)
        info_items = []
        if text_code:
            info_items.append(font2.render(text_code, True, (0, 0, 0)))
        if text2:
            info_items.append(font3.render(text2, True, (0, 0, 0)))
        if text3:
            info_items.append(font4.render(block_translate(text3.name, 'zh', default=text3.name), True, (0, 0, 0)))
        y = height - margin_bottom
        for surf in reversed(info_items):
            rect = surf.get_rect()
            rect.bottomleft = (10, y)
            screen.blit(surf, rect)
            y = rect.top - spacing
        pygame.display.flip()  
        if recording and video_writer: #录制帧
            raw = pygame.image.tostring(screen, 'RGB')
            frame = frombuffer(raw, dtype=uint8).reshape((height, width, 3))
            frame_bgr = frame[..., ::-1].copy()
            for _ in range(frames_per_update):
                video_writer.write(frame_bgr)
        frame = 1
        try:  
            frame = int(gtkb11)  
            if frame <= 0: 
                frame = 1   
        except ValueError:  
            pass
        clock.tick(frame)
    if recording and video_writer: #保存视频
        video_writer.release()
        print("录制结束，视频已保存为", out_video)
        print("正在合并背景音乐到视频中，请稍候...")
        delay = countdown_initial + 1 if countdown_initial > 0 else 0
        output_mp4 = "unicode_flash_with_audio.mp4"
        max_retries = 2
        success = False
        for attempt in range(max_retries + 1):
            if attempt > 0:
                print(f"重试合并 (第 {attempt} 次)...")
            success = merge_audio_to_video(out_video, ogg_path, output_mp4, delay)
            if success and os.path.exists(output_mp4):
                break
            else:
                if attempt < max_retries:
                    print("合并失败，等待后重试...")
                    sleep(1)
        if not success:
            print(f"⚠️ 经过 {max_retries} 次重试后合并仍然失败，请检查 FFmpeg 或手动合并。原始视频已保留：{out_video}")
    pygame.mixer.quit()
    pygame.quit()
    sys.exit()
def playing2():#多字体模式
    if offline_var is not None and offline_var.get(): #离线渲染优先：不启动 pygame，直接生成视频
        offline_multi()
        return
    recording = record_var is not None and record_var.get()
    if recording:
        out_video_check = "unicode_flash_multi.avi"
        out_audio_merged_check = "unicode_flash_multi_with_audio.mp4"
        if not check_overwrite_files([out_video_check, out_audio_merged_check]):
            return  # 取消文件覆盖
    gtkb4 = tkb4.get()
    gtkb6 = tkb6.get()
    gtkb11 = tkb11.get()
    gtkb13 = tkb13.get()
    gtkbscreenb = tkbscreenb.get()
    gtkbscreena = tkbscreena.get()
    text_files = [f for f in os.listdir('.') if f.endswith('.txt') and f.startswith('字符输出')]
    if not text_files:
        messagebox.showerror("错误", "没有找到字符文件！\n请先使用「生成字符文件」按钮创建文件。")
        return
    font_paths = []
    characters = {}
    font_names = {}
    total_chars = 0
    invalid_files = []
    for text_file in text_files:
        with open(text_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            if len(lines) >= 2:
                font_path = lines[0].strip()
                if not os.path.exists(font_path):
                    invalid_files.append(f"{text_file} (字体文件不存在: {font_path})")
                    print(f"警告：字体文件不存在：{font_path}，已跳过")
                    continue
                chars_str = lines[1].strip()
                font_paths.append(font_path)
                characters[font_path] = chars_str
                font_names[font_path] = get_font_name(font_path)
                total_chars += len(chars_str)
            else:
                invalid_files.append(text_file)
                print(f"警告：文件 {text_file} 内容不完整，已跳过")
    if not font_paths:
        msg = "所有字体字符文件均无效或为空。\n请使用「多字体选项」重新生成字符文件。"
        messagebox.showerror("错误", msg)
        return
    if invalid_files:
        msg = f"以下 {len(invalid_files)} 个字符文件无效，已跳过：\n\n" + "\n".join(invalid_files)
        msg += "\n\n请检查这些文件是否包含字体路径和字符序列。"
        messagebox.showwarning("文件跳过", msg)
    def hex_to_rgb(hex_color):
        try:
            hex_color = hex_color.lstrip('#')
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return r, g, b
        except ValueError:
            messagebox.showerror("错误", "颜色代码必须是6个16进制字符")
            sys.exit()
    root.destroy()
    pygame.init()
    pygame.mixer.init()
    ogg_path = get_ogg_path()
    pygame.mixer.music.load(ogg_path)
    pygame.display.set_icon(icon.get_pygame())
    clock = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    try:
        if gtkb13:
            countdown = int(gtkb13)
        else:
            countdown = -1
    except ValueError:
        countdown = -1 
    countdown_initial = countdown #保存初始倒计时值用于音频延迟
    char_index = 0
    file_index = 0
    global_index = 0
    width = 800
    height = 600
    try:
        if gtkbscreena:
            width = int(gtkbscreena)
        if gtkbscreenb:
            height = int(gtkbscreenb)
    except ValueError:
        width = 800
        height = 600
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Unicode快闪懒人版")
    font_size = int(float(min(width / 2, height / 2)))
    if gtkb6:
        try:
            font_size = int(float(gtkb6))
            if font_size <= 0:
                font_size = int(float(min(width / 2, height / 2)))
        except ValueError:
            pass
    default_font = getfont() #改用NotoSansSC字体
    font = pygame.font.Font(default_font, font_size)
    hex_color = gtkb4 if gtkb4 else "#FFFFFF"
    r, g, b = hex_to_rgb(hex_color)
    info_font_size = int(width/35)
    font2 = pygame.font.Font(default_font, info_font_size)
    font3 = pygame.font.Font(default_font, info_font_size) 
    font4 = pygame.font.Font(default_font, info_font_size)
    if recording:
        program_fps = 1
        try:
            program_fps = int(gtkb11)
            if program_fps <= 0:
                program_fps = 1
        except ValueError:
            pass
        record_fps = 60
        frames_per_update = max(1, int(record_fps / max(1, program_fps)))
        out_video = "unicode_flash_multi.avi"
        fourcc = VideoWriter_fourcc(*'MJPG')
        video_writer = VideoWriter(out_video, fourcc, record_fps, (width, height))
        if not video_writer.isOpened():
            print("错误：视频写入器初始化失败，请尝试安装合适的编码器或更换编码。")
            pygame.quit()
            sys.exit(1)
    else:
        video_writer = None
        record_fps = 60
    while countdown > -1:  #倒计时
        screen.fill((r, g, b))
        text = str(countdown)
        text_surface1 = font.render(text, True, (0, 0, 0))
        text_rect1 = text_surface1.get_rect(center=(width // 2, height // 2))
        screen.blit(text_surface1, text_rect1)
        pygame.display.flip()
        if recording and video_writer: # 录制倒计时帧（60帧）
            raw = pygame.image.tostring(screen, 'RGB')
            frame = frombuffer(raw, dtype=uint8).reshape((height, width, 3))
            frame_bgr = frame[..., ::-1].copy()
            start_time = time()
            for _ in range(record_fps):
                video_writer.write(frame_bgr)
            elapsed = time() - start_time
            if elapsed < 1.0:
                sleep(1.0 - elapsed)
        else:
            sleep(1.0)
        countdown -= 1
        text_code = ""
        text2 = ""
    pygame.mixer.music.play(-1)
    running = True
    all_done = False
    end_start_time = 0
    while running:
        if file_index >= len(font_paths):
            if not all_done:
                all_done = True
                end_start_time = time()
            if time() - end_start_time >= 5:
                running = False
                continue   # 跳过本次循环剩余绘制
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        hex_color = gtkb4 if gtkb4 else "#FFFFFF"
        r, g, b = hex_to_rgb(hex_color)
        screen.fill((r, g, b))
        pattern1 = re.compile(r'<reserved-[0-9A-Fa-f]*>') #字符名库内“未定义”的格式
        pattern2 = re.compile(r'<noncharacter-[0-9A-Fa-f]*>') #字符名库内“不是符号”的格式
        if file_index < len(font_paths):
            font_path = font_paths[file_index]
            if char_index < len(characters[font_path]):
                text = characters[font_path][char_index]
                char_index += 1
                global_index += 1
                print(text)
                text_code = f"U+{hex(ord(text))[2:].upper().zfill(4)}" #字符转16进制格式，0x替换为U+
                print(text_code)
                try:
                    text2 = name(text) #显示字符名字
                except ValueError:
                    text2 = charname(text) #备用显示字符名字
                print(text2)
                if pattern1.match(text2) or pattern2.match(text2):
                    continue  # 检测到字符名字为库内未定义或不是符号的格式则跳过
                try:
                    text3 = get_block_by_chr(text)
                    print(block_translate(text3.name, 'zh', default=text3.name)) #显示字符所在的区块中文译名
                except AttributeError:
                    continue #检测到未定义的区块跳过
                font = pygame.font.Font(font_path, font_size)
                try:
                    text_surface1 = font.render(text, True, (0, 0, 0))
                except pygame.error:
                    text_surface1 = font.render("", True, (0, 0, 0))  #给零宽字符一点尊严（指啥也不放）
                except ValueError:
                    continue #防止输出U+0000导致崩溃
                if text:
                    text_rect1 = text_surface1.get_rect(center=(width // 2, height // 2))
                    screen.blit(text_surface1, text_rect1)
                if text is not None: #左上角：字体和十进制码位
                    font_display_name = font_names.get(font_path, os.path.basename(font_path))
                    top_left_items = [
                        f"字体: {font_display_name}",
                        f"十进制: {ord(text)}"
                    ]
                    y_top = 10
                    for item in top_left_items:
                        surf = font2.render(item, True, (0, 0, 0))
                        rect = surf.get_rect(topleft=(10, y_top))
                        screen.blit(surf, rect)
                        y_top += surf.get_height() + 2
                if text is not None:  #右上角：总进度
                    progress_str = f"{global_index}/{total_chars}"
                    surf = font2.render(progress_str, True, (0, 0, 0))
                    rect = surf.get_rect(topright=(width - 10, 10))
                    screen.blit(surf, rect)
                font_height = font2.get_height()  #左下角：Unicode码位、字符名、所属区块
                spacing_factor = -0.1
                margin_factor = 0.0
                spacing = int(font_height * spacing_factor)
                margin_bottom = int(font_height * margin_factor)
                info_items = []
                if text_code:
                    info_items.append(font2.render(text_code, True, (0, 0, 0)))
                if text2:
                    info_items.append(font3.render(text2, True, (0, 0, 0)))
                if text3:
                    info_items.append(font4.render(block_translate(text3.name, 'zh', default=text3.name), True, (0, 0, 0)))
                y = height - margin_bottom
                for surf in reversed(info_items):
                    rect = surf.get_rect()
                    rect.bottomleft = (30, y)
                    screen.blit(surf, rect)
                    y = rect.top - spacing
                pygame.display.flip()
                if recording and video_writer: #录制帧
                    raw = pygame.image.tostring(screen, 'RGB')
                    frame = frombuffer(raw, dtype=uint8).reshape((height, width, 3))
                    frame_bgr = frame[..., ::-1].copy()
                    for _ in range(frames_per_update):
                        video_writer.write(frame_bgr)
                frame = 1
                try:
                    frame = int(gtkb11)
                    if frame <= 0:
                        frame = 1
                except ValueError:
                    pass
                clock.tick(frame)
            else:
                char_index = 0
                file_index += 1
        else:
            text = None
            text_code = None
            text2 = None
            text3 = None
            pygame.display.flip()
            if recording and video_writer: # 即使没有字符，也录制空白帧（保持视频连续）
                raw = pygame.image.tostring(screen, 'RGB')
                frame = frombuffer(raw, dtype=uint8).reshape((height, width, 3))
                frame_bgr = frame[..., ::-1].copy()
                for _ in range(frames_per_update):
                    video_writer.write(frame_bgr)
    if recording and video_writer: #保存视频
        video_writer.release()
        print("录制结束，视频已保存为", out_video)
    print("正在合并背景音乐到视频中，请稍候...") #合并音频
    delay = countdown_initial + 1 if countdown_initial > 0 else 0
    output_mp4 = "unicode_flash_multi_with_audio.mp4"
    max_retries = 2
    success = False
    for attempt in range(max_retries + 1):
        if attempt > 0:
            print(f"重试合并 (第 {attempt} 次)...")
        success = merge_audio_to_video(out_video, ogg_path, output_mp4, delay)
        if success and os.path.exists(output_mp4):
            break
        else:
            if attempt < max_retries:
                print("合并失败，等待后重试...")
                sleep(1)
    if not success:
        print(f"⚠️ 经过 {max_retries} 次重试后合并仍然失败，请检查 FFmpeg 或手动合并。原始视频已保留：{out_video}")
    pygame.mixer.quit()
    pygame.quit()
    sys.exit()
root = TkinterDnD.Tk()
root.title("Unicode快闪懒人版")
icon_path = icon.get_tk()
root.iconbitmap(icon_path)
# fontsui.iconbitmap("favicon.ico")  
root.geometry("1000x650")
button1 = tk.Button(root, text="初始化设置", command=start)
button1.place(anchor="center", relx=0.5, rely=0.5)
selected_font_path = []
selected_font_paths = [] 
root.mainloop()
