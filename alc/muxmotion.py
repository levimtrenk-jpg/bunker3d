import subprocess
subprocess.check_call(["ffmpeg","-y","-v","error","-framerate","8","-i","fr/f%03d.png","-vf","minterpolate=fps=30:mi_mode=blend","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","final.mp4"])
