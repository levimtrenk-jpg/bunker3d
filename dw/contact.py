from PIL import Image
ids=[60,200,330,420,520,620,720,850,950,1040]
ims=[Image.open('out/c%04d.png'%i).resize((216,384)) for i in ids]
s=Image.new('RGB',(216*5,768))
for k,im in enumerate(ims): s.paste(im,((k%5)*216,(k//5)*384))
s.save('/tmp/o/contact.png')
