import sys; sys.argv=['x','docs/cad/CAD-RESYNC-MOUNT/steps','docs/cad/CAD-RESYNC-MOUNT/sw_export.json','Tensioner','CableKnob','BoltGuide','RearLimbHolder','SliderBody_MidPlateV2','MirrorSliderBody_MidPlateV2','IgliCoating','RiserLeft','RiserRight','2x1 Oblong Slider']
sys.path.insert(0,'.'); sys.path.insert(0,'docs/cad/CAD-RESYNC-LAST')
import sw_export as E, os
os.makedirs(sys.argv[1],exist_ok=True)
for n in sys.argv[3:]: E.FILES.setdefault(n,'Components/%s.SLDPRT'%n)
E.FILES['2x1 Oblong Slider']='Bearings/2x1 Oblong Slider.SLDPRT'
E.main(*sys.argv[1:])
