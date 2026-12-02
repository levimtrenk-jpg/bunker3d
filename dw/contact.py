from PIL import Image
ids=[75,250,410,525,650,775,900,1060,1190,1300]
ims=[Image.open('out/c%04d.png'%i).resize((216,384)) for i in ids]
s=Image.new('RGB',(216*5,768))
for k,im in enumerate(ims): s.paste(im,((k%5)*216,(k//5)*384))
s.save('/tmp/o/contact.png')
