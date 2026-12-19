(function(job){
 var pref=app.preferences.rulerUnits,units=app.preferences.typeUnits,dialogs=app.displayDialogs;
 function layer(d,name){
  for(var i=0;i<d.layers.length;i++){var l=d.layers[i];if(l.name==name || (name=='演出名' && l.name=='演出名称'))return l}
  throw Error('图层不存在 '+name)
 }
 function replace(d,p){
  var name=p.key=='qr'?'购票二维码':'演出海报',old=layer(d,name);
  var f=app.open(File(p.file)),l;
  try{l=f.activeLayer.duplicate(d,ElementPlacement.PLACEATBEGINNING)}finally{f.close(SaveOptions.DONOTSAVECHANGES)}
  app.activeDocument=d; l.move(old,ElementPlacement.PLACEBEFORE);old.remove();l.name=name;
  var b=l.bounds;l.translate(UnitValue(p.px-b[0].as('px'),'px'),UnitValue(p.py-b[1].as('px'),'px'));
  d.activeLayer=l;executeAction(stringIDToTypeID('newPlacedLayer'),undefined,DialogModes.NO);
  d.activeLayer.name=name
 }
 function type(d,p){
  var l=layer(d,p.label),t=l.textItem;
  if(t.kind==TextType.PARAGRAPHTEXT){
   var n=d.artLayers.add();n.kind=LayerKind.TEXT;n.name=l.name;n.move(l,ElementPlacement.PLACEBEFORE);l.remove();l=n;t=l.textItem
  }
  var scale=72/d.resolution;
  t.contents=p.value.replace(/\n/g,'\r');
  t.font='HarmonyOS_Sans_SC_Black';
  if(p.label!='时间')t.size=UnitValue(p.size*scale,'pt');
  if(p.leading){t.useAutoLeading=false;t.leading=UnitValue(p.leading*scale,'pt')}
  t.tracking=p.tracking;
  var rgb=new SolidColor();rgb.rgb.hexValue=p.fill.slice(1);t.color=rgb;
  t.justification=p.right?Justification.RIGHT:Justification.LEFT;
  t.position=[UnitValue(p.x,'px'),UnitValue(p.y,'px')];
 }
 try{
  app.preferences.rulerUnits=Units.PIXELS;app.preferences.typeUnits=TypeUnits.POINTS;app.displayDialogs=DialogModes.NO;
  for(var k=0;k<job.length;k++){
   var a=job[k],d=app.open(File(a.template));
   try{
    if(Math.round(d.width.value)!=a.size[0]||Math.round(d.height.value)!=a.size[1])throw Error('母版尺寸改变 '+d.width+' '+d.height);
    for(var j=0;j<a.list.length;j++){
     var p=a.list[j];
     if(p.key=='info')continue;
     if(p.key)replace(d,p);else type(d,p)
    }
    var po=new PhotoshopSaveOptions();po.layers=true;po.embedColorProfile=true;po.maximizeCompatibility=true;
    d.saveAs(File(a.dest+'.psd'),po,true,Extension.LOWERCASE);
    var png=new PNGSaveOptions();png.compression=6;d.saveAs(File(a.dest+'.png'),png,true,Extension.LOWERCASE);
    if(a.kind=='vj'){d.flatten();var jpg=new JPEGSaveOptions();jpg.quality=12;d.saveAs(File(a.dest+'.jpg'),jpg,true,Extension.LOWERCASE)}
   }finally{d.close(SaveOptions.DONOTSAVECHANGES)}
  }
  return 'OK'
 }catch(e){return e+' line '+e.line+' '+(p?p.label||p.key:'')}
 finally{app.preferences.rulerUnits=pref;app.preferences.typeUnits=units;app.displayDialogs=dialogs}
})(JOB)
