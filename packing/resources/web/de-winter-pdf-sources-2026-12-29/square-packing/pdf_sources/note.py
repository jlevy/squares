# GPT-6.3 Astra
from refs import *
import io, math, sys, struct, zlib
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
W,H=A4
for name,file in [('I','artifacts/inter/Inter_400Regular'),('B','artifacts/inter/Inter_700Bold'),('D','dejavu/DejaVuSans'),('M','dejavu/DejaVuSansMono'),('S','dejavu/DejaVuSerif'),('T','dejavu/DejaVuSerif-Bold')]:
 fm.registerFont(TTFont(name,'/usr/share/fonts/truetype/'+file+'.ttf'))
ink='#16283E';teal='#006759';green='#065D54';text='#223850';muted='#465B70';rule='#C8D5DB';tint='#EFF6F4';blue='#EDF3F7';white='#FFFFFF'
L=44;Rr=W-L;B=Rr-L
def col(c):return HexColor(c)
def txt(x,y,s,size=10,f='I',color=text,a='l'):
 s=str(s)
 bad=[c for c in s if ord(c) not in fm.getFont(f).face.charWidths]
 assert not bad,(f,bad,s)
 width=fm.stringWidth(s,f,size)
 assert x+({'l':width,'c':width/2,'r':0}[a])<W-12 and x-({'l':0,'c':width/2,'r':width}[a])>10,(x,width,s)
 cv.setFillColor(col(color));cv.setFont(f,size)
 {'l':cv.drawString,'r':cv.drawRightString,'c':cv.drawCentredString}[a](x,H-y,s)
def rect(x,y,w,h,fill=tint,border=None):
 cv.setFillColor(col(fill))
 if border:cv.setStrokeColor(col(border));cv.setLineWidth(.6)
 cv.rect(x,H-y-h,w,h,fill=1,stroke=int(bool(border)))
def line(x,y,x1,y1,color=rule,width=.6):
 cv.setStrokeColor(col(color));cv.setLineWidth(width);cv.line(x,H-y,x1,H-y1)
def par(y,s,x=L,w=B,fs=10.6,lead=15.4,f='I',color=text):
 global used
 bad=[c for c in s if ord(c) not in fm.getFont(f).face.charWidths]
 assert not bad,(f,bad,s)
 p=Paragraph(escape(s),ParagraphStyle('p',fontName=f,fontSize=fs,leading=lead,textColor=col(color),allowWidows=1,allowOrphans=1))
 _,h=p.wrap(w,H)
 p.drawOn(cv,x,H-y-h)
 used=max(used,y+h)
 return y+h
def head(n,section,title):
 global page,used
 page=n;used=0
 txt(L,36,'SQUARE PACKING',9,'B',teal)
 txt(Rr,36,f'{n:02d}    /    '+section.upper(),8.7,'B',muted,'r')
 line(L,49,Rr,49,teal,1.3)
 fs=23
 while fm.stringWidth(title,'T',fs)>B:fs-=.5
 txt(L,90,title,fs,'T',ink)
 line(L,H-49,Rr,H-49)
 txt(L,H-29,'GPT-6.3 Astra  /  Directed by Joost de Winter',8.5,'I',muted)
 txt(Rr,H-29,f'29 December 2026     /     {n} of 5',8.5,'I',muted,'r')
def sub(y,s):
 txt(L,y+12,s,12.7,'B',ink);return y+22
def eq(y,s,fs=12.1):
 assert fm.stringWidth(s,'D',fs)<B,(s,fs)
 txt(W/2,y+fs,s,fs,'D',green,'c')
 return y+fs+6
def table(y,labels,rows,weights,rh=26,fs=9.9):
 ws=np.array(weights,dtype=float);ws*=B/ws.sum()
 for i,arr in enumerate([labels]+list(rows)):
  rect(L,y,B,rh,ink if not i else tint if i%2 else blue)
  x=L
  for j,(cell,w) in enumerate(zip(arr,ws)):
   f='B' if not i or not j else 'I'
   size=(fs-.45) if i==0 else fs
   if '≤' in str(cell):f='D'
   assert fm.stringWidth(str(cell),f,size)<w-12,(cell,w,f,size)
   txt(x+9 if not j else x+w-9,y+rh*.5+size*.35,cell,size,f,white if not i else text,'l' if not j else 'r')
   x+=w
  y+=rh
 return y
def end(y):
 print('page',page,'end',round(max(y,used),1))
 assert max(y,used)<H-56
 cv.showPage()
def chart(k):
 tab=(root/f'side{k}.txt').read_text().split('#')[0].split()
 h=12*k
 values=np.array(tab[4:4+h*h],float).reshape(h,h).T[::-1]/2**32
 colors=np.array([[253,248,231],[211,230,221],[59,161,148],[17,94,105],[19,40,67]])
 a=np.clip(values*2,0,4)
 arr=np.stack([np.interp(a,np.arange(5),colors[:,i]) for i in range(3)],axis=2).round().astype('uint8')
 # Lossless 1:1 numerical heatmap of the stored data, one sample per cell.
 def chunk(t,p):return struct.pack('>I',len(p))+t+p+struct.pack('>I',zlib.crc32(t+p))
 raw=b''.join(b'\x00'+row.tobytes() for row in arr)
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',h,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 return ImageReader(io.BytesIO(png)),colors
def page1():
 head(1,'The result','Packing 775 and 832 unit squares')
 y=par(108,'Let s(n) denote the least side of a square containing n closed unit squares with disjoint interiors. The tiles may be rotated freely and may touch.')
 y+=16
 rect(L,y,B,73,tint);line(W/2,y+13,W/2,y+60,'#ADCCC6',.8)
 for k,x in zip(ks,[L+B*.25,L+B*.75]):
  txt(x,y+31,f's({k*k-9}) = {k}',19.5,'T',teal,'c')
  txt(x,y+55,f's(n) = {k} for {k*k-9} ≤ n ≤ {k*k}',10.6,'D',ink,'c')
 y=sub(y+94,'Proof by a covering measure')
 y=par(y,'For each pair (K, n), take the open board D = (0, K) × (0, K). The corresponding table in the archive defines a finite nonnegative measure μ on D. The proof uses two inequalities.')
 y=eq(y+12,'μ(D) < n          and          μ(Q) ≥ 1  for every closed unit square Q ⊂ D.',12.1)
 y=par(y+10,'Suppose a packing fits in a square of side a < K. Choose a factor r with 1 < r < K/a, dilate the whole packing by r and centre it in D. In each enlarged tile take the concentric closed unit square of the same orientation.')
 y=par(y+9,'These unit squares lie strictly inside their enlarged tiles. They are therefore disjoint even on their boundaries. This matters because the measure assigns mass to lines. Adding their masses now gives μ(D) ≥ n, a contradiction.')
 y=par(y+9,'For the matching upper bound, remove nine tiles from the ordinary K × K unit grid. Adding back any number of those tiles and using monotonicity of s proves both stated ranges.')
 y=sub(y+19,'Exact mass comparison')
 rows=[]
 for k in ks:
  m=measure(k)[0];rows.append([str(k),str(k*k-9),f'{m.numerator} / {m.denominator}',trunc(k*k-m,10)])
 y=table(y,['Side K','Tiles n','Total mass μ(D)','K² − μ(D)'],rows,[61,61,239,146],28,10.2)
 y=par(y+10,'The deficits are rounded down to ten decimal places. Both exceed 9.01. The proof requires only a strict deficit greater than 9. No assertion about a linear programming optimum is needed.',fs=9.9,lead=14.1,color=muted)
 y=sub(y+16,'What must be verified')
 y=par(y,'Page 2 gives the exact mass formula. Pages 3 and 4 explain the continuous covering test. Page 5 reports the complete checks of each table. The accompanying source code and mathematical supplements give the full integer bounds and their derivations.')
 end(y)
def page2():
 head(2,'The measure','How the tables assign mass')
 y=par(108,'Subdivide each unit into q = 24 cells along each axis. A cell carries a constant density per unit area. On each interior line x = j or y = j at an integer j, a segment of length 1/q carries a constant density per unit length. Points have zero mass. Each density is a nonnegative integer divided by d = 2³².')
 y=sub(y+16,'Reconstruction by symmetry')
 y=par(y,'Write h = 12K. The first h numeric rows give a symmetric h × h area array for one quarter of the board. The next 14 rows give the vertical line densities at j = 1, …, 14, ordered by height within each row. Reflect across the two midlines and exchange coordinates to recover the full measure.')
 y=par(y+9,'Let A and L be the sums of the stored area and line entries. On side 28 let Z be the sum of the row at x = 14. On side 29 put Z = 0. Each area entry occurs four times. Each line entry occurs eight times, except on the central line, where it occurs four times.')
 y=eq(y+10,'μ(D) = [4A + 4q(2L − Z)] / (q²d).',13.2)
 y=table(y+9,['Side K','A','L','Z'],[[k]+[f'{s:,}' for s in measure(k)[1]] for k in ks],[56,162,154,135],24,9.95)
 y=sub(y+18,'Area density in the stored quarters')
 size=189
 for k,x in zip(ks,[L+B*.25,L+B*.75]):
  pic,colors=chart(k)
  txt(x,y+11,f'K = {k}     /     {12*k} × {12*k} cells',9.35,'B',muted,'c')
  cv.drawImage(pic,x-size/2,H-y-21-size,size,size)
  cv.setStrokeColor(col(rule));cv.setLineWidth(.45);cv.rect(x-size/2,H-y-21-size,size,size,stroke=1,fill=0)
 y+=size+35
 for j,(v,rgb) in enumerate(zip(['0','0.5','1','1.5','≥2'],colors)):
  x=W/2-145+62*j
  rect(x,y,21,10,'#%02x%02x%02x'%tuple(rgb),rule);txt(x+27,y+9,v,8.85,'I',muted)
 y=par(y+21,'The board corner is at lower left and the centre at upper right. The colour scale saturates at 2. Line densities are omitted from the pictures and counted in full in the mass calculation.',fs=9.5,lead=13.7,color=muted)
 end(y)
def page3():
 head(3,'Search domain','Every position and angle')
 y=sub(109,'Symmetry and the horizontal limit')
 y=par(y,'Reflect in the midlines to place the centre of a tile in the lower-left quarter of the board. Exchanging coordinates preserves that quarter and reverses the sign of the angle modulo a right angle. The measure is unchanged. It suffices to check 0 ≤ θ ≤ π/4.')
 y=par(y+9,'For a horizontal tile strictly inside D, small positive rotations about its centre stay inside D. Any closed neighbourhood of the tile eventually contains these rotations. Take a decreasing sequence of such neighbourhoods with intersection equal to the tile. Continuity from above of the finite measure gives the same lower bound at θ = 0, even when a tile edge lies on a weighted line.')
 y=sub(y+19,'Coordinates of a tilted tile')
 start=y
 y=par(y,'Use cell lengths as units. Let (x, y) be the lower-left corner of the bounding box and set u = tan(θ/2). The projections of one tile edge have lengths',w=310)
 txt(L+7,y+24,'C = q(1 − u²)/(1 + u²),     S = 2qu/(1 + u²).',11.3,'D',teal)
 y=par(y+40,'Starting at the left vertex and proceeding counterclockwise, the four vertex offsets from (x, y) are',w=310)
 txt(L+7,y+21,'(0, C),  (S, 0),  (S+C, S),  (C, S+C).',11.25,'D',teal)
 y+=33
 x=Rr-142;a=start+6;side=125
 theta=math.radians(24)
 s=side*math.sin(theta)/(math.cos(theta)+math.sin(theta));cc=side-s
 cv.setLineWidth(.9);cv.setStrokeColor(col('#94A6B6'));cv.setDash(3,2)
 cv.rect(x,H-a-side,side,side,fill=0,stroke=1);cv.setDash()
 p=cv.beginPath()
 for j,(xx,yy) in enumerate([(0,cc),(s,0),(side,s),(cc,side)]):
  (p.lineTo if j else p.moveTo)(x+xx,H-a-side+yy)
 p.close();cv.setFillColor(col('#D4EBE4'));cv.setStrokeColor(col(teal));cv.setLineWidth(1.25)
 cv.drawPath(p,fill=1,stroke=1)
 cv.setFillColor(col(ink));cv.circle(x+side/2,H-a-side/2,2.1,fill=1,stroke=0)
 txt(x-3,a+side+14,'(x, y)',8.8,'I',ink,'c')
 txt(x-9,a+side-cc/2+2,'C',9.7,'B',teal,'c')
 txt(x+22,a+side+14,'S',9.7,'B',teal,'c')
 txt(x+side*.59,a+side*.50-3,'centre',8.4,'I',ink)
 cv.setLineWidth(.6);cv.arc(x+s-25,H-a-side-25,x+s+25,H-a-side+25,0,24)
 txt(x+s+33,a+side-4,'θ',9.4,'D',teal)
 y=sub(max(y,start+156)+14,'The initial subdivision')
 y=par(y,'Cover 0 ≤ x, y ≤ q times the ceiling of K/2 with intervals one cell wide. Cover 0 ≤ u ≤ √2 − 1 with 27 intervals of width 1/64, clipping the last interval at the upper endpoint rounded up to a multiple of 2⁻⁵⁰. The total count is the product of the three interval counts.')
 y=table(y+11,['Side K','Intervals per axis','Tilt intervals','Starting boxes'],[[28,336,27,'3,048,192'],[29,360,27,'3,499,200']],[72,147,122,166],25)
 y=par(y+13,'The tile centre is (x + (C + S)/2, y + (C + S)/2). Since C + S increases up to π/4, the lower u endpoint gives a lower bound for each offset after outward rounding. This permits discarding boxes whose centres all lie outside the quarter.')
 y=par(y+9,'Each remaining box is accepted by a strict lower bound or subdivided into two children covering the parent. Both children are checked. Any unresolved box causes rejection.')
 end(y)
def page4():
 head(4,'Local inequalities','The integer test on one box')
 y=par(108,'In cell coordinates let g be the area density minus one. Write F for its integral over the tile Q. Let H be the sum of the chord integrals along weighted lines, with each line density multiplied by q. The change of length scale gives')
 y=eq(y+9,'q²(μ(Q) − 1) = F + H.',13)
 y=sub(y+13,'Area integral and edge motion')
 y=par(y,'On each row form a primitive of g in the horizontal direction. Integrating that primitive against dy along the four oriented edges gives F by slicing. Split each edge at the grid crossings. The primitive is affine on every resulting piece, so the reference integral uses only integer arithmetic with explicit rounding bounds.')
 y=par(y+9,'Join a reference placement to a point of the box by a straight segment in the coordinates (x, y, θ). Along a counterclockwise edge with tangent (a, b) and velocity (v, w), the coefficient multiplying the boundary density in the derivative of F is bv − aw. Integrating those coefficients at the reference gives a gradient G.')
 y=eq(y+10,'F(p) ≥ F(p₀) + G · (p − p₀) − Σᵢ hᵢ Vᵢ.',12.3)
 y=par(y+6,'Here h gives coordinate radii about the reference and V bounds the path-averaged changes of the gradient components. The smooth terms use cancellation between opposite edges. A jump contributes only while an edge point can cross a grid line. The checker bounds the affected parameter length and the density change over that interval.')
 y=sub(y+16,'Chords and small angles')
 y=par(y,'For small tilts the checker couples endpoints on consecutive lines. The resulting piecewise linear primitive can be minimized at endpoints and breakpoints. A second estimate adds the linear contributions of the area and chords before minimization. It bounds possible changes in density and the curvature of the chord endpoints. A valid positive bound from either calculation suffices.')
 y=sub(y+16,'Integer rounding and acceptance')
 y=par(y,'A tick is 1/(576 × 2⁴⁴) of mass. The checker rounds each enclosure outwards and deducts a further 2²⁰ ticks for the residual errors. It requires a strictly positive lower bound after these deductions. Signed overflow or an invalid shift stops the checked build.')
 y+=16
 rect(L,y,B,84,tint);txt(L+11,y+19,'Where to audit the bounds',10.3,'B',teal)
 y2=par(y+26,'Sections 2 and 5 of rigorous/CORE-PROOF.md give asa.jp’s argument. In extend/, CHECK24.md gives the scales and error budget, SmallTilt.md and AllTilts.md prove the moving-edge and chord estimates, and Arithmetic.md covers the integer implementation.',L+11,B-22,9.45,13.55)
 end(max(y+84,y2))
def page5():
 head(5,'Replay','Full verification results')
 runs={k:get(k,'side') for k in ks}
 y=par(108,'The ordinary search evaluates a bound to decide whether to subdivide. The faster replay reads just the split directions and checks both children. Each terminal region goes through the ordinary verifier. The split data cannot assert an inequality or remove a region.')
 rows=[['Starting boxes']+[f'{((k+1)//2)**2*24**2*27:,}' for k in ks]]
 for mode,title in [('plain','Ordinary bound evaluations'),('guided','Guided bound evaluations')]:
  rows.append([title]+[format(get(k,mode)['counts'][-1][0],',') for k in ks])
 for i,x in [(1,'Accepted terminal boxes'),(2,'Boxes outside the quarter')]:
  rows.append([x]+[f"{runs[k]['counts'][-1][i]:,}" for k in ks])
 rows+=[['Smallest accepted bound in ticks']+[f"{runs[k]['minimum']:,}" for k in ks],['Unresolved boxes, both methods',0,0]]
 for mode,label in [('plain','Ordinary'),('guided','Guided')]:
  rows.append([label+' CPU seconds']+[f"{direct(k,mode)['CPU']:,.2f}" for k in ks])
  rows.append([label+' elapsed seconds']+[f"{direct(k,mode)['wall']:,.2f}" for k in ks])
 y=table(y+12,['Native build, eight threads','Side 28','Side 29'],rows,[257,125,125],20.0,9.5)
 y=par(y+8,'Both methods gave the same terminal counts and minimum for each side. Times cover the C verifier on Linux x86-64 with GCC 14.2.0 and AVX-512, excluding compilation and unpacking. The scalar build also completed both cases with and without split data. See Replay.md for the partition proof and logs.',fs=9.4,lead=13.3,color=muted)
 y=sub(y+14,'Reproduce either equality')
 rect(L,y,B,46,blue);txt(L+12,y+17,'python replay.py --side 28 --threads 8',10.25,'M',ink);txt(L+12,y+35,'python replay.py --side 29 --threads 8',10.25,'M',ink)
 y=par(y+56,'Run from the extracted proof folder using Python 3.9 or later and 64-bit GCC with OpenMP and signed 128-bit integers. The Fast archive uses the recorded splits by default. Add --plain to compute every split or --scalar to disable AVX-512. The launcher checks hashes, recomputes the mass, compiles the checker and validates the full transcript. A partial run proves no equality.',fs=10.05,lead=14.15)
 y=sub(y+14,'Search and credit')
 y=par(y,'GPT-6.3 Astra performed the search, produced the tables and ran the checks under the direction of Joost de Winter. The covering method, base integer checker and original data are due to asa.jp. The search started from side-30 weights and used the full cell and line densities on each board.',fs=10.05,lead=14.15)
 y=par(y+7,'The geometric estimates carry over from the proofs for sides 30 and 41. The two tables and faster replay are new here. These computer-assisted proofs await independent review. There is no Lean formalization of either case.',fs=9.6,lead=13.6,color=muted)
 end(y)
def create(pages,file):
 global cv
 cv=Canvas(file,pagesize=(W,H),pageCompression=1)
 cv.setTitle('Packing 775 and 832 unit squares')
 cv.setSubject('Computer-assisted proofs of s(775) = 28 and s(832) = 29')
 cv.setAuthor('GPT-6.3 Astra under the direction of Joost de Winter')
 for p in pages:p()
 cv.save()
if __name__=='__main__':create([page1,page2,page3,page4,page5],str(root/'SquareMath-775-832.pdf'))
