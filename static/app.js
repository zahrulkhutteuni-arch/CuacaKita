
let cuacaAktif = null;
const $ = id => document.getElementById(id);
function status(msg){$("status").textContent=msg}
function emoji(c){if(/badai petir/i.test(c))return "⛈️";if(/hujan|gerimis/i.test(c))return "🌧️";if(/kabut/i.test(c))return "🌫️";if(/mendung/i.test(c))return "🌥️";if(/berawan/i.test(c))return "🌤️";if(/salju/i.test(c))return "❄️";return "☀️"}
async function muatCuaca(lat,lon,lokasi){
  status("Sedang mengambil data cuaca...");
  try{
    const r=await fetch(`/api/cuaca?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&lokasi=${encodeURIComponent(lokasi)}`);
    const d=await r.json();if(!r.ok||!d.berhasil)throw Error(d.pesan||"Data cuaca gagal dimuat.");
    cuacaAktif=d;$("weather").classList.remove("hidden");
    $("weatherName").textContent=d.cuaca;$("weatherEmoji").textContent=emoji(d.cuaca);
    $("placeName").textContent=d.lokasi;$("weatherTime").textContent="Pembaruan: "+d.waktu;
    $("temp").textContent=d.suhu+" °C";$("feels").textContent=d.terasa+" °C";
    $("humidity").textContent=d.kelembapan+" %";$("rain").textContent=d.hujan+" mm";
    $("wind").textContent=d.angin+" km/jam";$("coords").textContent=Number(d.latitude).toFixed(3)+", "+Number(d.longitude).toFixed(3);
    $("forecast").innerHTML=d.prakiraan.map(x=>`<div class="day"><b>${x.tanggal}</b><span>${emoji(x.cuaca)} ${x.cuaca}</span><span>${x.min}° – ${x.maks}°C</span><span>Peluang hujan: ${x.peluang_hujan ?? "-"}%</span></div>`).join("");
    status("Data cuaca berhasil diperbarui.");
  }catch(e){status(e.message)}
}
$("gpsBtn").onclick=()=>{
  if(!navigator.geolocation){status("Browser tidak mendukung GPS.");return}
  status("Meminta izin lokasi...");
  navigator.geolocation.getCurrentPosition(p=>muatCuaca(p.coords.latitude,p.coords.longitude,"Lokasi GPS Anda"),
    e=>status("GPS tidak tersedia/izin ditolak. Silakan cari kota secara manual."),
    {enableHighAccuracy:true,timeout:12000});
};
$("searchBtn").onclick=async()=>{
  const q=$("cityInput").value.trim();if(!q){status("Masukkan nama kota.");return}
  status("Mencari lokasi...");
  try{const r=await fetch("/api/cari-lokasi?q="+encodeURIComponent(q));const d=await r.json();if(!r.ok)throw Error(d.pesan);await muatCuaca(d.lat,d.lon,d.lokasi)}catch(e){status(e.message)}
};
$("cityInput").addEventListener("keydown",e=>{if(e.key==="Enter")$("searchBtn").click()});
$("photoForm").onsubmit=async e=>{
  e.preventDefault();const f=$("photo").files[0];if(!f)return;
  $("photoResult").textContent="Model sedang memproses foto. Pertama kali dapat memerlukan waktu untuk mengunduh model...";
  const fd=new FormData();fd.append("foto",f);
  try{const r=await fetch("/api/deteksi-foto",{method:"POST",body:fd});const d=await r.json();if(!r.ok)throw Error(d.pesan);
    $("photoResult").innerHTML="<b>Hasil prediksi:</b>"+d.hasil.map(x=>`<div class="result-row"><span>${x.cuaca}</span><b>${x.keyakinan}%</b></div>`).join("");
  }catch(err){$("photoResult").textContent=err.message}
};
function bubble(txt,who){const el=document.createElement("div");el.className="bubble "+who;el.textContent=txt;$("chat").appendChild(el);$("chat").scrollTop=$("chat").scrollHeight}
$("chatForm").onsubmit=async e=>{
  e.preventDefault();const q=$("question").value.trim();if(!q)return;
  bubble(q,"user");$("question").value="";
  bubble("Sedang menyiapkan jawaban...","bot");const waiting=$("chat").lastChild;
  try{const r=await fetch("/api/tanya-ai",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pertanyaan:q,cuaca:cuacaAktif})});
    const d=await r.json();waiting.textContent=d.jawaban||"Maaf, belum ada jawaban.";
  }catch(err){waiting.textContent="Tidak dapat menghubungi asisten saat ini."}
};
