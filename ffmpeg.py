import os
import subprocess

def clear_path(path):
    # 去除拖拽文件进窗口时自动产生的引号和多余空格
    return path.strip().strip('"')

def run_ffmpeg(cmd):
    print("\n--- 执行命令 ---")
    print(cmd)
    try:
        subprocess.run(cmd, shell=True, check=True)
        print("\n[成功] 处理完成！")
    except subprocess.CalledProcessError:
        print("\n[错误] FFmpeg 执行失败，请检查文件格式或路径。")

def main():
    print("================================")
    print("    FFmpeg 自动化工具")
    print("================================")
    print("1. 压制字幕 (1视频 + 1字幕)")
    print("2. 合并/替换音频 (1视频 + 1音频)")
    print("3. 提取音频 (1视频 -> FLAC)")
    print("4. 纯压制视频 (1视频 -> HEVC_NVENC)")
    print("================================")
    
    choice = input("请输入功能编号 (1-4): ").strip()

    if choice == '1':
        print("\n[功能: 压制字幕]")
        v = clear_path(input("请拖入【视频文件】并回车: "))
        s = clear_path(input("请拖入【字幕文件(.ass)】并回车: "))
        output = os.path.splitext(v)[0] + "_subed.mp4"
        # 注意：subtitles 滤镜在路径处理上比较敏感，这里对冒号做了特殊转义处理
        v_escaped = v.replace("\\", "/").replace(":", "\\:")
        s_escaped = s.replace("\\", "/").replace(":", "\\:")
        cmd = f'ffmpeg -i "{v}" -vf "subtitles=\'{s_escaped}\'" -c:v hevc_nvenc -preset slow -rc vbr -cq 23 -b:v 0 "{output}"'
        run_ffmpeg(cmd)

    elif choice == '2':
        print("\n[功能: 合并/替换音频]")
        v = clear_path(input("请拖入【视频文件】并回车: "))
        a = clear_path(input("请拖入【音频文件(.wav/.flac)】并回车: "))
        output = os.path.splitext(v)[0] + "_mixed.mp4"
        cmd = f'ffmpeg -hwaccel cuda -i "{v}" -i "{a}" -map 0:v:0 -map 1:a:0 -c:v copy -c:a flac "{output}"'
        run_ffmpeg(cmd)

    elif choice == '3':
        print("\n[功能: 提取音频]")
        v = clear_path(input("请拖入【视频文件】并回车: "))
        output = os.path.splitext(v)[0] + ".flac"
        cmd = f'ffmpeg -i "{v}" -vn -c:a flac "{output}"'
        run_ffmpeg(cmd)

    elif choice == '4':
        print("\n[功能: 纯压制视频]")
        v = clear_path(input("请拖入【视频文件】并回车: "))
        output = os.path.splitext(v)[0] + "_encoded.mp4"
        cmd = f'ffmpeg -i "{v}" -c:v hevc_nvenc -preset slow -rc vbr -cq 23 -b:v 0 "{output}"'
        run_ffmpeg(cmd)

    else:
        print("无效选择")

    input("\n按下回车键退出...")

if __name__ == "__main__":
    main()
