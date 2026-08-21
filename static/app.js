document.getElementById('beverageForm').onsubmit=async(e)=>{
e.preventDefault();
const btn=e.target.querySelector('button');
btn.innerText='Predicting...';btn.disabled=true;
const data={
energy_100g:parseFloat(document.getElementById('energy').value),
fat_100g:parseFloat(document.getElementById('fat').value),
saturated_fat_100g:parseFloat(document.getElementById('satfat').value),
carbohydrates_100g:parseFloat(document.getElementById('carbs').value),
sugars_100g:parseFloat(document.getElementById('sugar').value),
fiber_100g:parseFloat(document.getElementById('fiber').value),
proteins_100g:parseFloat(document.getElementById('protein').value),
salt_100g:parseFloat(document.getElementById('salt').value),
fruits_veg_100g:parseFloat(document.getElementById('fruit').value),
alcohol_100g:parseFloat(document.getElementById('alcohol').value),
caffeine_100g:parseFloat(document.getElementById('caffeine').value)/1000
};
try{
const r1=await fetch('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
const g=await r1.json();
const r2=await fetch('/reformulate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
const rf=await r2.json();
const div=document.getElementById('result');
const gc='grade-'+g.grade.charAt(0);
let h=`<div class="${gc}" style="display:block;padding:25px;border-radius:10px;text-align:center;margin-bottom:20px">`;
h+=`<div class="grade-title">${g.grade}</div>`;
h+=`<div class="confidence">Confidence: ${(g.confidence*100).toFixed(1)}%</div></div>`;
h+=`<div class="suggestions"><h3>Reformulation Tips:</h3><ul>`;
rf.suggestions.forEach(s=>h+=`<li>${s}</li>`);
h+=`</ul></div>`;
div.innerHTML=h;div.style.display='block';
}catch(err){alert('Error: '+err.message);}
btn.innerText='Predict Health Score';btn.disabled=false;
};