export function chooseLevel(pixels,previous=-1,limits=[110,32],h=.16){
 if(![-1,0,1,2].includes(previous)||!Array.isArray(limits)||limits.length!==2||!limits.every(x=>Number.isFinite(x)&&x>0)||limits[0]<=limits[1])throw Error('Invalid LOD policy');
 if(!Number.isFinite(pixels)||pixels<0||!Number.isFinite(h)||h<0||h>=1)throw Error('Invalid LOD input');
 if(previous<0)return pixels>=limits[0]?0:pixels>=limits[1]?1:2;
 if(previous===0)return pixels<limits[0]*(1-h)?(pixels<limits[1]*(1-h)?2:1):0;
 if(previous===1)return pixels>limits[0]*(1+h)?0:pixels<limits[1]*(1-h)?2:1;
 return pixels>limits[0]*(1+h)?0:pixels>limits[1]*(1+h)?1:2;
}
