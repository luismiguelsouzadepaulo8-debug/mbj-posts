// Uso: node gerar.js post.json pasta-de-saida
// post.json é uma lista de peças (ver exemplos/). Caminho de foto é relativo ao post.json.
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
let pw;try{pw=require('playwright')}catch{pw=require(path.join(require('child_process').execSync('npm root -g').toString().trim(),'playwright'))}
(async()=>{
  const [json,saida]=process.argv.slice(2);
  if(!json||!saida){console.error('Uso: node gerar.js post.json pasta-de-saida');process.exit(2)}
  const base=path.dirname(path.resolve(json)),pecas=JSON.parse(fs.readFileSync(json,'utf8'));
  fs.mkdirSync(saida,{recursive:true});
  const nav=await pw.chromium.launch({args:['--allow-file-access-from-files']});
  const pag=await nav.newPage({viewport:{width:1080,height:1920}});
  await pag.goto(pathToFileURL(path.join(__dirname,'modelo.html')).href);
  let ruim=0;
  for(const p of pecas){
    for(const f of p.fotos||[])f.arquivo=pathToFileURL(path.resolve(base,f.arquivo)).href;
    const {h,avisos}=await pag.evaluate(d=>montar(d),p);
    const arq=path.join(saida,p.nome+'.jpg');
    await pag.screenshot({path:arq,type:'jpeg',quality:93,clip:{x:0,y:0,width:1080,height:h}});
    console.log(arq,avisos.length?'ATENÇÃO: '+avisos.join('; '):'ok');ruim+=avisos.length;
  }
  await nav.close();process.exit(ruim?1:0);
})();
