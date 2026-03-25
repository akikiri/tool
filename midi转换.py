import mido
import os
import sys

def scale_midi_tempo():
    print("--- MIDI 曲速缩放工具 ---")
    
    # 1. 输入文件名并检查是否存在
    input_file = input("请输入原始 MIDI 文件路径 (例如 input.mid): ").strip()
    if not os.path.exists(input_file):
        print(f"错误：找不到文件 '{input_file}'，请检查文件名是否正确。")
        return

    try:
        # 2. 获取曲速输入
        old_bpm_str = input("请输入当前的错误曲速 (例如 120): ").strip()
        target_bpm_str = input("请输入想要的实际曲速 (例如 102.5): ").strip()
        
        old_bpm = float(old_bpm_str)
        target_bpm = float(target_bpm_str)
        
        # 3. 计算缩放比例
        ratio = old_bpm / target_bpm
        
        # 4. 处理 MIDI
        mid = mido.MidiFile(input_file)
        new_mid = mido.MidiFile()
        new_mid.ticks_per_beat = mid.ticks_per_beat
        
        print("\n正在处理中...")
        
        for track in mid.tracks:
            new_track = mido.MidiTrack()
            for msg in track:
                # 缩放所有消息的时间间隔
                new_time = int(round(msg.time * ratio))
                new_msg = msg.copy(time=new_time)
                
                # 如果消息包含曲速标记，则更新它
                if msg.type == 'set_tempo':
                    new_msg.tempo = mido.bpm2tempo(target_bpm)
                
                new_track.append(new_msg)
            new_mid.tracks.append(new_track)
        
        # 5. 生成输出文件名
        base_name, ext = os.path.splitext(input_file)
        output_file = f"{base_name}_{target_bpm}bpm{ext}"
        
        new_mid.save(output_file)
        
        print("-" * 30)
        print(f"成功导出！")
        print(f"保存路径: {output_file}")
        print(f"缩放比例: {ratio:.4f}")
        print(f"提示：在 DAW 中打开此文件时，请将工程曲速设为 {target_bpm}。")
        print("-" * 30)

    except ValueError:
        print("错误：曲速必须是数字，请不要输入字母或其他符号。")
    except Exception as e:
        print(f"发生未知错误: {e}")

if __name__ == "__main__":
    scale_midi_tempo()
    input("\n按回车键退出...")
