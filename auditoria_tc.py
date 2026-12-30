"""Control reproducible. Ejecutar python auditoria_tc.py desde la raíz con Node.js instalado."""
import json
import math
import subprocess
from pathlib import Path
from motor import evaluar, CURVAS, espesor, transmision

# NCRP 147, figs. A.2 y A.3. Edwards (2025), tabla 4.
datos = {
 120: [[2.246,5.73,.547],[.0383,.0142,.658],[.261,1.331,.419],[.043,.059,.444],[.016,.033,.583]],
 140: [[2.009,3.99,.342],[.0336,.0122,.519],[.229,1.396,.618],[.038,.055,.462],[.019,.029,1.012]]
}
series = [
 [['C','Cuerpo',60,50,1.35,250,.138],['H','Cabeza',40,20,1,300,.223]],
 [['C','Cuerpo',150,770],['H','Cabeza',30,1680]],
 [['A',100,200,300,120]]
]
casos=[]
for kv in datos:
 for ruta in range(3):
  series[2][0][-1]=kv
  for d,t,p in [(3,1,.02),(5,.2,.1),(1,1,1e-9),(100,1,.02)]:
   for i,mat in enumerate(['Plomo','Concreto']):
    for x in ([0,.01,1.25,3,4,10] if not i else [0,1,101,300,301,1000]):
     punto=['A',d,t,p,mat,x]+([2] if ruta==2 else [])
     proyecto=dict(format='TC09',kv=kv,active=ruta,series=series,sites=[[[None,punto]]]*2)
     r=evaluar(proyecto)[0]
     k=[27.8168/d**2,46.116/d**2,.3][ruta]
     assert math.isclose(r['K'],k,rel_tol=1e-12) and r['mm']==x
     assert math.isclose(r['B'],min(1,p/(t*k)),rel_tol=1e-12)
     a,b,g=datos[kv][i]
     tope=[3,300][i]
     y=min(x,tope)
     cota=k*t*(1+(1+b/a)*math.expm1(a*g*y))**(-1/g)
     assert math.isclose(cota,r['residual'],rel_tol=1e-12)
     esperado='Sin evaluar' if not x else 'Cumple P' if cota<=p else 'Requiere verificación adicional' if x>tope else 'No cumple P'
     assert r['estado']==esperado
     casos.append([kv,ruta,i,x,k,t,p,r])
for kv in datos:
 for n,curva in enumerate(CURVAS[kv].values()):
  assert list(curva[:3])==datos[kv][n]
  for j in range(101):
   x=curva[3]*j/100
   assert math.isclose(espesor(transmision(x,curva),curva),x,abs_tol=1e-10)
for path in ('editor/index.html','Blindaje-TC-v1.0-RC9.html'):
 s=Path(path).read_text(encoding='utf-8')
 def fragment(a,b):
  i=s.index(a)
  return s[i:s.index(b,i)]
 js='\n'.join(line for line in s.splitlines() if line.startswith(('const curves=', 'function loadCT(', 'function loadDLP(', 'function transmission(', 'function thickness(')))
 js+='\n'+fragment('function checkExistingTC','function rayFields')+fragment('function stepsTC','let expandSteps')+fragment('function scatterEdwardsTC','function exportTC')
 js+=fragment('const eqNames=', 'function updateEquivTC')
 js+="""
 const [samples,ref,series]=JSON.parse(require("fs").readFileSync(0,"utf8"))
 let comparisons=0
 for(const v of [120,140])for(let i=0;i<5;i++)for(const frac of [0,.1,.5,1]){
  const x=frac*[3.6,200,30,200,100][i]
  const models=eqModels(v,i,x)
  if(models.length!==(i<2?2:1))throw Error('Modelos')
  for(const m of models){
   if(x>m.limit){if(m.B!==null)throw Error('Origen');continue}
   for(const r of m.rows){
    if(r.y===null){if(transmission(r.limit,r.params)<=m.B)throw Error('Intervalo')}
    else check(transmission(r.y,r.params),m.B)
    comparisons++
   }
  }
 }
 check(eqModels(120,0,3)[0].rows[1].y,thickness(transmission(3,ref[120][0]),ref[120][1]))
 console.log('Equivalencias comprobadas:',comparisons)
 

 let mapMode=false,kv={value:120}
 function check(v,w){if(!Number.isFinite(v)||Math.abs(v-w)>1e-10*Math.max(1,Math.abs(w)))throw Error([v,w])}
 for(const v of [120,140]){
  kv.value=v
  const extra=scatterEdwardsTC([[0,0,.5]])
  const actual=curves[v].concat(extra.map(r=>r[2]))
  if(JSON.stringify(actual)!==JSON.stringify(ref[v]))throw Error('Coeficientes')
  for(const [i,c] of actual.entries()){
   const limit=[3,300,30,200,100][i]
   let last=1
   for(let j=0;j<=100;j++){
    const x=limit*j/100,B=transmission(x,c)
    if(j && !(B<last && B>0))throw Error('Monotonía')
    check(thickness(B,c),x);last=B
   }
  }
 }
 for(const [v,ruta,i,x,k,t,p,r] of samples){
  const c=curves[v],a=checkExistingTC(i,x,k,t,p,c)
  const total=stepsTC(series[ruta],[2],ruta).reduce((z,item)=>z+item[2],0)
  check(total,[27.8168,46.116,.3][ruta])
  check(a.residual,r.residual)
  if(verdictTC(i,x,a.ratio)!==r.estado)throw Error('Dictamen')
  if(x>[3,300][i]&&!detailExistingTC(i,x,a.ratio,a.residual).includes('≤'))throw Error('Cota')
  for(const [idx,key] of ['Pb','concreto'].entries()){
   const val=thickness(r.B,c[idx])
   if(r[key]===null){if(val<=[3,300][idx])throw Error(key)}
   else check(val,r[key])
  }
 }
 """
 subprocess.run(['node','-e',js],input=json.dumps([casos,datos,series]),text=True,check=True)
 print(path,len(casos),'casos y 1010 puntos de curva correctos')
print('Python: 404 inversiones por bisección correctas')
