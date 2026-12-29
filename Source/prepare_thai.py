"""Make frame-aligned speech from the three original recordings using FFmpeg."""
import subprocess
from pathlib import Path

voice = Path(__file__).resolve().parents[1] / 'Voice'
# Mono at 48 kHz. The trim points are in samples. One film frame = 2,000 samples.
TAKES = {
    'TH': ('sound1_hello.m4a', 25000, 87, 4.0),
    'TH2': ('sound2_tagline.m4a', 63000, 38, 3.2),
    'TH3': ('sound3_happy_to_help.m4a', 28000, 93, 4.6),
}

def ffmpeg(source, filters, destination):
    subprocess.run(['ffmpeg','-threads','1','-filter_threads','1','-loglevel','error','-y',
                    '-i',str(source),*filters,'-map_metadata','-1',str(destination)],check=True)

def prepare():
    for code,(original, start, frames, gain) in TAKES.items():
        samples = 2000 * frames
        output = voice / ('Intro-' + code + '.wav')
        # Fades stay within room tone. All pauses and timing inside the line survive.
        graph = (f'pan=mono|c0=0.5*c0+0.5*c1,atrim=start_sample={start}:end_sample={start+samples},'
                 f'asetpts=PTS-STARTPTS,volume={gain}dB,afade=t=in:ss=0:ns=720,'
                 f'afade=t=out:ss={samples-1680}:ns=1680')
        ffmpeg(voice/'Originals'/original,['-af',graph,'-ar','48000','-c:a','pcm_s16le'],output)
        ffmpeg(output,['-c:a','libmp3lame','-q:a','2'],output.with_suffix('.mp3'))

if __name__=='__main__':prepare()
