(function(a){
 var pref=app.userInteractionLevel,d;
 function rgb(hex){
  var c=new RGBColor();c.red=parseInt(hex.substr(1,2),16);c.green=parseInt(hex.substr(3,2),16);c.blue=parseInt(hex.substr(5,2),16);return c
 }
 function rect(x,y,w,h,color){
  var r=d.pathItems.rectangle(a.size[1]-y,x,w,h);r.filled=true;r.fillColor=rgb(color);r.stroked=false
 }
 try{
  app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
  d=app.documents.add(DocumentColorSpace.RGB,a.size[0],a.size[1]);d.artboards[0].artboardRect=[0,a.size[1],a.size[0],0];
  rect(0,0,a.size[0],a.size[1],'#e5e5e5');
  for(var j=0;j<a.list.length;j++){
   var p=a.list[j];
   if(p.key){
    var im=d.placedItems.add();im.file=File(p.file);
    var r=Math.min(p.w/im.width,p.h/im.height);im.resize(r*100,r*100);im.position=[p.x+(p.w-im.width)/2,a.size[1]-p.y-(p.h-im.height)/2];im.embed()
   }else if(p.line){rect(p.x,p.y,p.w,p.h,p.fill)}
   else{
    var t=d.textFrames.pointText([p.x,a.size[1]-p.y]);t.contents=p.value.replace(/\n/g,'\r');t.name=p.label;
    t.textRange.characterAttributes.textFont=app.textFonts.getByName(p.latin?'PlusJakartaSans-Bold':p.weight==700?'HarmonyOS_Sans_SC_Bold':'HarmonyOS_Sans_SC');t.textRange.characterAttributes.size=p.size;t.textRange.characterAttributes.fillColor=rgb(p.fill);
    if(p.leading){t.textRange.characterAttributes.autoLeading=false;t.textRange.characterAttributes.leading=p.leading}
    if(p.center)t.left=p.x-t.width/2
   }
  }
  var opts=new IllustratorSaveOptions();opts.pdfCompatible=true;d.saveAs(File(a.dest+'.ai'),opts);
  var png=new ExportOptionsPNG24();png.artBoardClipping=true;png.transparency=false;png.horizontalScale=png.verticalScale=100;d.exportFile(File(a.dest+'.png'),ExportType.PNG24,png);
  return 'OK'
 }catch(e){return e+' line '+e.line+' '+j+' '+p.label}
 finally{if(d)d.close(SaveOptions.DONOTSAVECHANGES);app.userInteractionLevel=pref}
})(JOB)
