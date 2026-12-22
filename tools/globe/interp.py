from PIL import Image,ImageChops,ImageStat
import glob,os,shutil,subprocess
src=sorted(glob.glob('wk/????.jpg')); print('src',len(src))
for i,f in enumerate(src): shutil.copy(f,f'tmpi/{i:04d}.jpg')
subprocess.run('ffmpeg -v error -y -framerate 15 -i tmpi/%04d.jpg -vf minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1 -start_number 126 tmpi/o_%04d.png',shell=True,check=True)
outs=sorted(glob.glob('tmpi/o_*.png')); print('out',len(outs))
d=lambda a,b:sum(ImageStat.Stat(ImageChops.difference(a.resize((162,288)),b.resize((162,288)))).mean)
off=[]
for n in (150,240,300):
    r=Image.open(f'wk/{n:04d}.jpg').convert('RGB'); c=min(range(n-126-6,n-126+7),key=lambda i:d(Image.open(outs[i]).convert('RGB'),r)); off.append(c-(n-126))
print('offset',off)
for n in range(126,436):
    p=f'wk/{n:04d}.jpg'
    if os.path.exists(p): Image.open(p).save(f'wi/{n:04d}.png')
    else: Image.open(outs[min(len(outs)-1,max(0,n-126+off[1]))]).save(f'wi/{n:04d}.png')
