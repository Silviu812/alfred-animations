"""Photo relief puppet in source pixels. All frame buffers use premultiplied BGRA."""
import math
import cv2
import numpy as np

X0,Y0=740,47
W,H=430,492
cv2.setNumThreads(3)

def field(dx,dy):
    a,b=np.broadcast_arrays(dx,dy)
    return np.dstack((a,b)).astype(np.float32)

class ReliefFace:
    def __init__(self,portrait,outline):
        rgb=np.asarray(portrait.convert("RGB"))[Y0:Y0+H,X0:X0+W].copy()
        self.y,self.x=np.mgrid[Y0:Y0+H,X0:X0+W].astype("float32")
        y,x=self.y,self.x
        mask=np.zeros((H,W),np.uint8)
        cv2.fillPoly(mask,[np.array(outline,np.int32)-[X0,Y0]],255)
        # Refine the traced silhouette against actual image edges in a narrow band.
        kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))
        labels=np.where(mask,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype("uint8")
        labels[cv2.dilate(mask,kernel)==0]=cv2.GC_BGD
        labels[cv2.erode(mask,kernel)>0]=cv2.GC_FGD
        labels[y>=537]=cv2.GC_BGD
        cv2.setRNGSeed(3)
        cv2.grabCut(rgb,labels,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
        fg=(labels%2).astype(np.uint8)
        inside=cv2.distanceTransform(fg,cv2.DIST_L2,5)
        outside=cv2.distanceTransform(1-fg,cv2.DIST_L2,5)
        alpha=np.clip(.5+(inside-outside-.35)/3.4,0,1)
        alpha=alpha*alpha*(3-2*alpha)
        # Bring the colour of the subject to the subpixel boundary, avoiding a dark fringe.
        colour=rgb[:,:,::-1].copy()
        border=(alpha>0)&(inside<2.3)
        core=(inside>=2.3).astype(np.float32)
        weight=cv2.GaussianBlur(core,(9,9),1.7)
        extension=cv2.GaussianBlur(colour*core[:,:,None],(9,9),1.7)/np.maximum(.0001,weight[:,:,None])
        colour[border]=np.clip(extension[border],0,255).astype(np.uint8)
        self.texture=np.dstack((colour*alpha[:,:,None],255*alpha)).astype(np.uint8)
        self.identity=field(x-X0,y-Y0)
        def bump(cx,cy,rx,ry):
            return np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
        # Convex head, proud nose, cheeks and glasses; the collar sits on the pivot.
        depth=85*np.sqrt(np.maximum(0,1-((x-932)/170)**2-((y-316)/184)**2))
        depth+=28*bump(962,350,26,24)+18*bump(894,292,51,48)+15*bump(1036,294,44,50)
        neck=np.clip((487-y)/34,0,1)
        self.yaw=field(-depth*neck,(x-944)*.065*neck)
        self.pitch=field((x-944)*.06*neck,depth*neck)
        self.roll=field((y-486)*neck,-(x-934)*neck)
        self.mouth=field(1.3*bump(956,438,47,13),-10*bump(952,457,46,9)+2*bump(955,438,45,13))
        self.brow=field(0*x,2.8*bump(901,196,47,14)+2*bump(1016,200,41,14))
        self.work=self.identity.copy()
        self.warped=np.empty_like(self.texture)
        self.lids=[]
        for cx,cy,rx,ry,eyeline in [(891,294,32,30,267),(1030,299,21,27,274)]:
            l,t=cx-rx-X0-2,cy-ry-Y0-2
            xx,yy=x[t:t+2*ry+5,l:l+2*rx+5],y[t:t+2*ry+5,l:l+2*rx+5]
            edge=np.sqrt(np.maximum(0,1-((xx-cx)/rx)**2))
            bottom=cy+ry*edge;top=np.maximum(eyeline,cy-ry*edge)
            self.lids.append((l,t,xx,yy,top,bottom))
        self.ring_angle=np.linspace(0,2*math.pi,97)

    def brass(self,img,pts,thickness):
        points=np.rint(pts*16).astype(np.int32)
        cv2.polylines(img,[points],False,(33,75,117,255),thickness+2,cv2.LINE_AA,4)
        cv2.polylines(img,[points],False,(64,158,224,255),thickness,cv2.LINE_AA,4)
        highlight=points[:max(2,len(points)//3)]-np.array([6,9],np.int32)
        cv2.polylines(img,[highlight],False,(178,223,251,255),max(1,thickness//3),cv2.LINE_AA,4)

    def gold_ring(self,img,cx,cy,rx,ry,tube,turn=0):
        # Analytic tubular section with a softbox reflection and subpixel coverage.
        x1=max(0,int(cx-rx-tube-2));x2=min(W,int(cx+rx+tube+3))
        y1=max(0,int(cy-ry-tube-2));y2=min(H,int(cy+ry+tube+3))
        yy,xx=self.y[y1:y2,x1:x2]-Y0-cy,self.x[y1:y2,x1:x2]-X0-cx
        a=xx/rx;b=(yy-turn*a)/ry
        grad=np.maximum(.001,np.sqrt((a/rx)**2+(b/ry)**2))
        distance=(a*a+b*b-1)/(2*grad)
        across=np.clip(distance/tube,-1,1)
        nz=np.sqrt(1-across*across)
        nx=across*a/(rx*grad);ny=across*b/(ry*grad)
        light=np.clip(.55*nz-.45*nx-.67*ny,0,1)
        highlight=np.exp(-((.75*nz-.53*ny-.30*nx-.94)/.064)**2)
        brightness=.32+.56*light
        alpha=np.clip(tube+.55-np.abs(distance),0,1)
        region=img[y1:y2,x1:x2]
        for channel,(base,shine) in enumerate([(96,129),(191,78),(249,28)]):
            value=np.minimum(255,base*brightness+shine*highlight)
            region[:,:,channel]=(1-alpha)*region[:,:,channel]+alpha*value
        region[:,:,3]=region[:,:,3]*(1-alpha)+255*alpha

    def frame(self,t,jaw,blink,elapsed,opacity=1):
        yaw=.085*math.sin(.87*t)+.021*math.sin(2*t)
        pitch=.043*math.sin(1.18*t)+jaw*.023
        roll=.019*math.sin(.93*t+.3)
        pos=self.work
        cv2.scaleAdd(self.yaw,yaw,self.identity,dst=pos)
        for f,v in [(self.pitch,pitch),(self.roll,roll),(self.mouth,jaw),(self.brow,math.sin(1.5*t)+jaw*.45)]:
            cv2.scaleAdd(f,v,pos,dst=pos)
        # Close the lids with pixels from Alfred's porcelain lids, retaining their lighting.
        if blink>.002:
            for l,top,xx,yy,a,b in self.lids:
                reg=pos[top:top+yy.shape[0],l:l+yy.shape[1],1]
                src=reg+Y0
                edge=a+(b-a)*blink
                active=(src>a)&(src<b)&(b>a+1)
                sample=np.where(src<edge,a-1.8+(src-a)/np.maximum(1,edge-a)*1.8,
                                a+(src-edge)*(b-a)/np.maximum(1,b-edge))
                reg[active]=(sample[active]-Y0)
        cv2.remap(self.texture,pos,None,cv2.INTER_LINEAR,dst=self.warped,borderMode=cv2.BORDER_CONSTANT)
        out=self.warped
        # Project brass loops from a turning plane; their silhouettes and reflections rotate together.
        axis=940-X0+roll*(486-145)+15*yaw
        anchor=145-Y0-10*pitch
        spin=t*1.45
        self.brass(out,np.array([[axis,anchor-51],[axis+1,anchor-3]]),4)
        for offset in [-10,10]:
            self.gold_ring(out,axis+offset*math.cos(spin),anchor-63+offset*math.sin(spin)*.13,
                           max(2.8,11.8*abs(math.cos(spin))),17.5,3.1,1.2*math.sin(spin))
        phase=(elapsed-1.45)%7 if elapsed>=1.45 else 7
        swing=math.sin(math.pi*phase/2.1)**2 if phase<2.1 else 0
        mx=1040-X0+67*swing+77*yaw+roll*(486-290)
        my=295-Y0+73*swing-72*pitch+roll*100
        rx=44*(1-.18*swing+.4*yaw);ry=56-4*swing
        p=np.linspace(0,1,40)
        chain=np.column_stack((mx+rx-3-45*p*p+7*np.sin(p*math.pi),my+16+(H-my-13)*p))
        self.brass(out,chain,1)
        self.gold_ring(out,mx,my,rx,ry,2.8,3*swing)
        return out
