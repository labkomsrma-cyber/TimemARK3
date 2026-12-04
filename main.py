import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  Upload, Download, RefreshCw, Image as ImageIcon, Clock, MapPin,
  Building2, Sliders, CheckCircle2, Trash2, Eye, Sparkles, Type,
  Palette, Layout, ShieldCheck, Calendar, RotateCcw, Camera, Check
} from 'lucide-react';

// Daftar hari dan bulan dalam Bahasa Indonesia
const HARI_ID = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
const BULAN_ID = [
  'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
];

// Helper mengonversi string ISO YYYY-MM-DD menjadi "Senin, 30 November 2026"
const formatIsoToIndonesianDate = (isoStr) => {
  if (!isoStr) return '';
  const parts = isoStr.split('-');
  if (parts.length !== 3) return isoStr;
  const year = parseInt(parts[0], 10);
  const monthIdx = parseInt(parts[1], 10) - 1;
  const day = parseInt(parts[2], 10);
  const dateObj = new Date(year, monthIdx, day);
  if (isNaN(dateObj.getTime())) return isoStr;
  const hari = HARI_ID[dateObj.getDay()];
  const bulan = BULAN_ID[monthIdx] || '';
  return `${hari}, ${day} ${bulan} ${year}`;
};

export default function App() {
  // State untuk gambar yang diunggah
  const [imageSrc, setImageSrc] = useState(null);
  const [imageObj, setImageObj] = useState(null);
  const [fileName, setFileName] = useState('dokumentasi-sekolah-rakyat');
  const [showOriginal, setShowOriginal] = useState(false);

  // State untuk Logo Kustom (opsional jika pengguna ingin mengganti placeholder)
  const [customLogoObj, setCustomLogoObj] = useState(null);

  // State Data Timestamp (Default sesuai permintaan)
  const [data, setData] = useState({
    instansi: 'SRT 1 KAB PASURUAN',
    tanggalIso: '2026-11-30',
    tanggal: 'Senin, 30 November 2026',
    lokasi: 'Murjati, Lajuk, Kec. Gondang Wetan',
    kabProv: 'Pasuruan, Jawa Timur',
    kodePos: '67174',
    jam: '08:32',
    statusVerified: 'Verified',
    brandTop: 'Timemark',
    brandBottom: 'Camera',
  });

  // State Pengaturan Desain & Editor
  const [settings, setSettings] = useState({
    scale: 1.0,              // Ukuran keseluruhan timestamp (0.6 - 1.5)
    position: 'bottom',      // 'bottom' | 'top'
    bgOpacity: 0.85,         // Transparansi background gelap (0 - 1)
    boxOpacity: 0.90,        // Transparansi kotak jam cokelat kehitaman
    accentColor: '#FACC15',  // Warna kuning keemasan
    fontFamily: 'sans-serif',// 'sans-serif' | 'monospace' | 'serif'
    dateFormat: 'full',      // 'full' | 'short' | 'iso'
    timeFormat: '24h',       // '24h' | '12h'
    showLogo: true,
    showVerified: true,
    showBrand: true,
    exportFormat: 'image/jpeg',
    exportQuality: 0.95,
  });

  // State Tab Editor di Panel Kanan
  const [activeTab, setActiveTab] = useState('data'); // 'data' | 'design'
  const [isDragging, setIsDragging] = useState(false);
  const [notification, setNotification] = useState(null);

  const canvasRef = useRef(null);
  const fileInputRef = useRef(null);
  const logoInputRef = useRef(null);

  // Fungsi menampilkan notifikasi ringan
  const showToast = (msg) => {
    setNotification(msg);
    setTimeout(() => setNotification(null), 3000);
  };

  // Membuat contoh foto default saat pertama kali dibuka agar user langsung melihat hasil
  useEffect(() => {
    const createDefaultSamplePhoto = () => {
      const tempCanvas = document.createElement('canvas');
      tempCanvas.width = 1600;
      tempCanvas.height = 1066;
      const ctx = tempCanvas.getContext('2d');

      // Background ilustrasi gedung sekolah / suasana pagi yang estetik
      const skyGrad = ctx.createLinearGradient(0, 0, 0, 750);
      skyGrad.addColorStop(0, '#1e3a8a');
      skyGrad.addColorStop(0.5, '#3b82f6');
      skyGrad.addColorStop(1, '#93c5fd');
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, 1600, 1066);

      // Matahari pagi lembut
      ctx.fillStyle = 'rgba(254, 240, 138, 0.35)';
      ctx.beginPath();
      ctx.arc(1280, 240, 140, 0, Math.PI * 2);
      ctx.fill();

      // Siluet pegunungan (Gunung Arjuno/Bromo feel di Pasuruan)
      ctx.fillStyle = '#1e40af';
      ctx.beginPath();
      ctx.moveTo(0, 680);
      ctx.lineTo(350, 420);
      ctx.lineTo(720, 650);
      ctx.lineTo(1150, 380);
      ctx.lineTo(1600, 640);
      ctx.lineTo(1600, 1066);
      ctx.lineTo(0, 1066);
      ctx.fill();

      // Lapangan upacara & Gedung Sekolah Rakyat
      ctx.fillStyle = '#334155';
      ctx.fillRect(0, 680, 1600, 386);

      // Gedung Sekolah
      ctx.fillStyle = '#f8fafc';
      ctx.fillRect(220, 460, 1160, 240);
      // Atap Limasan
      ctx.fillStyle = '#991b1b';
      ctx.beginPath();
      ctx.moveTo(180, 460);
      ctx.lineTo(300, 360);
      ctx.lineTo(1300, 360);
      ctx.lineTo(1420, 460);
      ctx.closePath();
      ctx.fill();

      // Jendela & Pintu Sekolah
      ctx.fillStyle = '#1e293b';
      for (let x = 280; x <= 1220; x += 140) {
        ctx.fillRect(x, 510, 80, 100);
      }
      ctx.fillStyle = '#78350f';
      ctx.fillRect(750, 520, 100, 180);

      // Tiang Bendera & Merah Putih
      ctx.strokeStyle = '#e2e8f0';
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(800, 230);
      ctx.lineTo(800, 690);
      ctx.stroke();

      ctx.fillStyle = '#dc2626';
      ctx.fillRect(804, 235, 110, 36);
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(804, 271, 110, 36);

      // Teks halus di tengah foto contoh
      ctx.fillStyle = 'rgba(255,255,255,0.65)';
      ctx.font = '600 28px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('CONTOH FOTO DOKUMENTASI KEGIATAN SEKOLAH RAKYAT', 800, 140);
      ctx.font = '400 22px sans-serif';
      ctx.fillText('Unggah foto Anda di panel kanan untuk mulai mengedit', 800, 178);

      const img = new Image();
      img.onload = () => {
        setImageObj(img);
        setImageSrc(tempCanvas.toDataURL('image/jpeg', 0.92));
      };
      img.src = tempCanvas.toDataURL('image/jpeg', 0.92);
    };

    createDefaultSamplePhoto();
  }, []);

  // Fungsi mengambil waktu & tanggal otomatis dari perangkat
  const syncDeviceTime = () => {
    const now = new Date();
    const hari = HARI_ID[now.getDay()];
    const tgl = now.getDate();
    const bulan = BULAN_ID[now.getMonth()];
    const tahun = now.getFullYear();

    const monthPadded = String(now.getMonth() + 1).padStart(2, '0');
    const dayPadded = String(tgl).padStart(2, '0');
    const isoDate = `${tahun}-${monthPadded}-${dayPadded}`;

    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');

    setData((prev) => ({
      ...prev,
      tanggalIso: isoDate,
      tanggal: `${hari}, ${tgl} ${bulan} ${tahun}`,
      jam: `${hours}:${minutes}`,
    }));
    showToast('Tanggal & jam berhasil disinkronkan dengan waktu perangkat!');
  };

  // Handler perubahan input kalender (date picker)
  const handleCalendarDateChange = (e) => {
    const isoVal = e.target.value;
    setData((prev) => ({
      ...prev,
      tanggalIso: isoVal,
      tanggal: isoVal ? formatIsoToIndonesianDate(isoVal) : prev.tanggal,
    }));
  };

  // Handler Upload Foto Utama
  const handleFileChange = (file) => {
    if (!file) return;
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      showToast('Format file tidak didukung. Gunakan JPG, PNG, atau WEBP.');
      return;
    }

    const cleanName = file.name.replace(/\.[^/.]+$/, '');
    setFileName(`${cleanName}-timestamp`);

    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        setImageObj(img);
        setImageSrc(e.target.result);
        setShowOriginal(false);
        showToast('Foto berhasil dimuat dengan resolusi penuh!');
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  };

  // Handler Upload Logo Kustom (Opsional)
  const handleLogoUpload = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      const img = new Image();
      img.onload = () => {
        setCustomLogoObj(img);
        showToast('Logo kustom berhasil diterapkan!');
      };
      img.src = ev.target.result;
    };
    reader.readAsDataURL(file);
  };

  // Helper format tampilan jam (24h atau 12h)
  const getFormattedTime = useCallback((rawTime) => {
    if (settings.timeFormat === '24h') return rawTime;
    const [hStr, mStr] = rawTime.split(':');
    const h = parseInt(hStr, 10);
    if (isNaN(h)) return rawTime;
    const ampm = h >= 12 ? 'PM' : 'AM';
    const h12 = h % 12 || 12;
    return `${String(h12).padStart(2, '0')}:${mStr || '00'} ${ampm}`;
  }, [settings.timeFormat]);

  // Helper format tampilan tanggal
  const getFormattedDate = useCallback((rawDate) => {
    if (settings.dateFormat === 'full') return rawDate;
    // Coba parsing sederhana jika format default "Senin, 30 November 2026"
    const parts = rawDate.replace(',', '').split(' ');
    if (parts.length >= 4) {
      const day = parts[1].padStart(2, '0');
      const monthIdx = BULAN_ID.findIndex(
        (b) => b.toLowerCase() === parts[2].toLowerCase()
      );
      const year = parts[3];
      if (monthIdx !== -1) {
        const monthNum = String(monthIdx + 1).padStart(2, '0');
        if (settings.dateFormat === 'short') {
          return `${day}/${monthNum}/${year}`;
        }
        if (settings.dateFormat === 'iso') {
          return `${year}-${monthNum}-${day}`;
        }
      }
    }
    return rawDate;
  }, [settings.dateFormat]);

  // Fungsi menggambar Logo Outline Sekolah Rakyat (Line Art Hitam Putih Tajam di Canvas)
  const drawSekolahRakyatOutlineLogo = (ctx, x, y, size) => {
    ctx.save();
    // Kotak putih dengan sudut sedikit membulat
    const radius = size * 0.14;
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.roundRect(x, y, size, size, radius);
    ctx.fill();

    // Border tipis hitam halus pada kotak putih
    ctx.strokeStyle = 'rgba(0,0,0,0.18)';
    ctx.lineWidth = Math.max(1.5, size * 0.015);
    ctx.stroke();

    if (customLogoObj) {
      // Jika user mengunggah logo sendiri, render dengan filter grayscale/kontras tinggi
      const pad = size * 0.12;
      ctx.save();
      ctx.filter = 'grayscale(100%) contrast(140%)';
      ctx.drawImage(customLogoObj, x + pad, y + pad, size - pad * 2, size - pad * 2);
      ctx.restore();
      ctx.restore();
      return;
    }

    // Ilustrasi Logo Resmi Sekolah Rakyat (Atap Rumah, Teks Sekolah Rakyat + Senyum, Buku Terbuka, & Pulpen di Kanan)
    const pad = size * 0.08;
    const s = size - pad * 2;
    const ox = x + pad;
    const oy = y + pad;

    ctx.fillStyle = '#0F172A';
    ctx.strokeStyle = '#0F172A';
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // 1. Atap Rumah di Bagian Atas
    ctx.lineWidth = Math.max(2.2, s * 0.044);
    ctx.beginPath();
    ctx.moveTo(ox + s * 0.06, oy + s * 0.36);
    ctx.lineTo(ox + s * 0.43, oy + s * 0.06);
    ctx.lineTo(ox + s * 0.79, oy + s * 0.33);
    ctx.stroke();

    // 2. Teks "Sekolah" & "Rakyat" bergaya ramah membulat
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 ${s * 0.19}px "Comic Sans MS", "Chalkboard SE", "Trebuchet MS", sans-serif`;
    ctx.fillText('Sekolah', ox + s * 0.43, oy + s * 0.42);

    // Garis senyum melengkung di bawah huruf "ol" pada kata Sekolah
    ctx.lineWidth = Math.max(1.8, s * 0.032);
    ctx.beginPath();
    ctx.arc(ox + s * 0.48, oy + s * 0.49, s * 0.062, 0.15 * Math.PI, 0.85 * Math.PI);
    ctx.stroke();

    ctx.font = `800 ${s * 0.185}px "Comic Sans MS", "Chalkboard SE", "Trebuchet MS", sans-serif`;
    ctx.fillText('Rakyat', ox + s * 0.42, oy + s * 0.65);

    // 3. Buku Terbuka di Bagian Bawah
    ctx.lineWidth = Math.max(2.2, s * 0.048);
    ctx.beginPath();
    // Lengkungan atas halaman kiri ke tengah lalu ke kanan
    ctx.moveTo(ox + s * 0.03, oy + s * 0.82);
    ctx.quadraticCurveTo(ox + s * 0.24, oy + s * 0.72, ox + s * 0.43, oy + s * 0.84);
    ctx.quadraticCurveTo(ox + s * 0.62, oy + s * 0.72, ox + s * 0.82, oy + s * 0.80);
    ctx.stroke();

    // Sampul/alas buku bagian bawah yang tebal
    ctx.lineWidth = Math.max(2.5, s * 0.055);
    ctx.beginPath();
    ctx.moveTo(ox + s * 0.02, oy + s * 0.87);
    ctx.quadraticCurveTo(ox + s * 0.23, oy + s * 0.79, ox + s * 0.37, oy + s * 0.89);
    ctx.quadraticCurveTo(ox + s * 0.43, oy + s * 0.93, ox + s * 0.49, oy + s * 0.89);
    ctx.quadraticCurveTo(ox + s * 0.64, oy + s * 0.79, ox + s * 0.85, oy + s * 0.86);
    ctx.stroke();

    // 4. Pulpen / Pena Fountain di Sisi Kanan
    ctx.save();
    ctx.translate(ox + s * 0.87, oy + s * 0.45);
    ctx.rotate(0.14); // Sedikit miring ke kanan atas

    const penW = s * 0.095;
    const penH = s * 0.56;

    // Tutup atas pulpen membulat
    ctx.beginPath();
    ctx.roundRect(-penW / 2, -penH * 0.55, penW, penH * 0.28, [penW / 2, penW / 2, 0, 0]);
    ctx.fill();

    // Klip pulpen di kanan atas
    ctx.beginPath();
    ctx.roundRect(penW * 0.52, -penH * 0.48, penW * 0.24, penH * 0.22, 2);
    ctx.fill();

    // Badan pulpen utama
    ctx.beginPath();
    ctx.rect(-penW / 2, -penH * 0.22, penW, penH * 0.48);
    ctx.fill();

    // Mata pena (Nib) di ujung bawah
    ctx.beginPath();
    ctx.moveTo(-penW * 0.45, penH * 0.28);
    ctx.lineTo(penW * 0.45, penH * 0.28);
    ctx.lineTo(penW * 0.62, penH * 0.44);
    ctx.lineTo(0, penH * 0.65);
    ctx.lineTo(-penW * 0.62, penH * 0.44);
    ctx.closePath();
    ctx.fill();

    // Lubang kecil & celah putih pada mata pena
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(0, penH * 0.44, penW * 0.13, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = Math.max(1, s * 0.012);
    ctx.beginPath();
    ctx.moveTo(0, penH * 0.44);
    ctx.lineTo(0, penH * 0.65);
    ctx.stroke();

    ctx.restore();
    ctx.restore();
  };

  // Fungsi menggambar ikon centang kuning dalam lingkaran kuning (Verified Badge)
  const drawVerifiedBadge = (ctx, x, y, radius, color) => {
    ctx.save();
    // Lingkaran kuning luar (semi-transparan glow lembut)
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();

    // Tanda centang tegas di dalam lingkaran
    ctx.strokeStyle = '#18181B'; // Gelap kontras tinggi di atas lingkaran kuning
    ctx.lineWidth = Math.max(2, radius * 0.26);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(x - radius * 0.42, y + radius * 0.02);
    ctx.lineTo(x - radius * 0.1, y + radius * 0.35);
    ctx.lineTo(x + radius * 0.45, y - radius * 0.32);
    ctx.stroke();
    ctx.restore();
  };

  // CORE RENDERER: Menggambar foto & seluruh komposisi watermark Timemark Camera ke Canvas
  const renderCanvas = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas || !imageObj) return;

    const ctx = canvas.getContext('2d');
    const W = imageObj.naturalWidth || imageObj.width;
    const H = imageObj.naturalHeight || imageObj.height;

    // Set ukuran canvas sama persis dengan resolusi asli foto agar tidak pecah/blur
    canvas.width = W;
    canvas.height = H;

    // 1. Gambar foto asli
    ctx.clearRect(0, 0, W, H);
    ctx.drawImage(imageObj, 0, 0, W, H);

    // Jika mode "Lihat Foto Asli", hentikan di sini
    if (showOriginal) return;

    // Hitung skala proporsional berdasarkan sisi terpendek/lebar foto agar selalu rapi di foto portrait maupun landscape
    const baseUnit = Math.min(W, H * 1.15) * 0.022 * settings.scale;
    const padX = baseUnit * 1.35;
    const padY = baseUnit * 1.25;

    // Font family pilihan
    const fontStack =
      settings.fontFamily === 'monospace'
        ? '"Courier New", Courier, monospace'
        : settings.fontFamily === 'serif'
        ? 'Georgia, "Times New Roman", serif'
        : '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';

    // Ukuran komponen berdasarkan baseUnit
    const logoSize = settings.showLogo ? baseUnit * 4.5 : 0;
    const logoGap = settings.showLogo ? baseUnit * 0.75 : 0;

    // Kotak jam cokelat kehitaman di sebelah kanan logo
    const timeText = getFormattedTime(data.jam);
    const timeFontSize = baseUnit * 2.55;
    ctx.font = `800 ${timeFontSize}px ${fontStack}`;
    const timeTextWidth = ctx.measureText(timeText).width;

    const verifiedBadgeRadius = baseUnit * 0.58;
    const verifiedText = data.statusVerified || 'Verified';
    const verifiedFontSize = baseUnit * 0.88;
    ctx.font = `700 ${verifiedFontSize}px ${fontStack}`;
    const verifiedTextWidth = settings.showVerified
      ? verifiedBadgeRadius * 2 + baseUnit * 0.45 + ctx.measureText(verifiedText).width
      : 0;

    const timeBoxPadX = baseUnit * 0.95;
    const timeBoxHeight = settings.showLogo ? logoSize : baseUnit * 4.2;
    const timeBoxWidth = Math.max(
      timeTextWidth + timeBoxPadX * 2,
      verifiedTextWidth + timeBoxPadX * 2,
      baseUnit * 7.2
    );

    // Bagian Teks Bawah (Instansi, Tanggal, Alamat Lengkap)
    const instansiFontSize = baseUnit * 1.38;
    const metaFontSize = baseUnit * 1.02;
    const lineSpacing = baseUnit * 1.48;

    // Gabungkan alamat lengkap secara rapi
    const alamatBaris1 = data.lokasi.trim();
    const alamatBaris2 = [data.kabProv.trim(), data.kodePos.trim()]
      .filter(Boolean)
      .join(', ');

    const textLines = [
      { text: data.instansi.toUpperCase(), size: instansiFontSize, weight: '800', color: '#FFFFFF' },
      { text: getFormattedDate(data.tanggal), size: metaFontSize, weight: '600', color: '#F3F4F6' },
    ];
    if (alamatBaris1) {
      textLines.push({ text: alamatBaris1, size: metaFontSize, weight: '500', color: '#E5E7EB' });
    }
    if (alamatBaris2) {
      textLines.push({ text: alamatBaris2, size: metaFontSize, weight: '500', color: '#E5E7EB' });
    }

    const textBlockHeight =
      instansiFontSize + (textLines.length - 1) * lineSpacing + baseUnit * 0.35;

    // Total tinggi keseluruhan blok overlay watermark
    const rowGap = baseUnit * 0.85;
    const totalOverlayHeight = timeBoxHeight + rowGap + textBlockHeight + padY * 1.6;

    // Tentukan koordinat Y berdasarkan posisi ('bottom' atau 'top')
    const isBottom = settings.position === 'bottom';
    const overlayStartY = isBottom ? H - totalOverlayHeight : 0;

    // 2. Gambar Background Gelap Transparan / Gradient Hitam agar tulisan selalu terbaca jelas
    ctx.save();
    const bgGrad = isBottom
      ? ctx.createLinearGradient(0, overlayStartY - baseUnit * 1.5, 0, H)
      : ctx.createLinearGradient(0, 0, 0, totalOverlayHeight + baseUnit * 1.5);

    if (isBottom) {
      bgGrad.addColorStop(0, 'rgba(0, 0, 0, 0)');
      bgGrad.addColorStop(0.22, `rgba(10, 10, 12, ${settings.bgOpacity * 0.65})`);
      bgGrad.addColorStop(1, `rgba(8, 8, 10, ${Math.min(0.98, settings.bgOpacity + 0.08)})`);
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, overlayStartY - baseUnit * 1.5, W, totalOverlayHeight + baseUnit * 1.5);
    } else {
      bgGrad.addColorStop(0, `rgba(8, 8, 10, ${Math.min(0.98, settings.bgOpacity + 0.08)})`);
      bgGrad.addColorStop(0.78, `rgba(10, 10, 12, ${settings.bgOpacity * 0.65})`);
      bgGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, W, totalOverlayHeight + baseUnit * 1.5);
    }
    ctx.restore();

    // Koordinat Baris Atas Watermark (Logo + Kotak Jam Cokelat Kehitaman)
    const topRowY = isBottom
      ? H - padY - textBlockHeight - rowGap - timeBoxHeight
      : padY;

    let currentX = padX;

    // 3. Gambar Kotak Logo Sekolah Rakyat (Outline Hitam Putih) di Kiri
    if (settings.showLogo) {
      drawSekolahRakyatOutlineLogo(ctx, currentX, topRowY, logoSize);
      currentX += logoSize + logoGap;
    }

    // 4. Gambar Kotak Horizontal Cokelat Kehitaman (Transparansi ~90%) di Kanan Logo
    ctx.save();
    const boxRadius = baseUnit * 0.55;
    // Warna cokelat kehitaman khas Timemark Camera (#1E1815 / #231C18)
    ctx.fillStyle = `rgba(28, 22, 19, ${settings.boxOpacity})`;
    ctx.beginPath();
    ctx.roundRect(currentX, topRowY, timeBoxWidth, timeBoxHeight, boxRadius);
    ctx.fill();

    // Garis tepi tipis elegan
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
    ctx.lineWidth = Math.max(1, baseUnit * 0.06);
    ctx.stroke();

    // Teks Jam Besar Condensed/Bold Putih
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `800 ${timeFontSize}px ${fontStack}`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';

    const timeY = settings.showVerified
      ? topRowY + timeBoxHeight * 0.40
      : topRowY + timeBoxHeight * 0.52;

    ctx.fillText(timeText, currentX + timeBoxPadX, timeY);

    // Status Verified dengan Lingkaran Kuning & Centang di dalam kotak jam
    if (settings.showVerified) {
      const badgeX = currentX + timeBoxPadX + verifiedBadgeRadius;
      const badgeY = topRowY + timeBoxHeight * 0.77;
      drawVerifiedBadge(ctx, badgeX, badgeY, verifiedBadgeRadius, settings.accentColor);

      ctx.fillStyle = settings.accentColor;
      ctx.font = `700 ${verifiedFontSize}px ${fontStack}`;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(
        verifiedText,
        badgeX + verifiedBadgeRadius + baseUnit * 0.42,
        badgeY + baseUnit * 0.03
      );
    }
    ctx.restore();

    // 5. Bagian Bawah Foto: Garis Vertikal Kuning + Nama Instansi + Tanggal + Alamat Lengkap
    const textBlockTopY = topRowY + timeBoxHeight + rowGap;
    const barWidth = Math.max(3, baseUnit * 0.26);
    const barTextGap = baseUnit * 0.68;

    // Gambar Garis Vertikal Kuning di Sisi Kiri
    ctx.save();
    ctx.fillStyle = settings.accentColor;
    ctx.beginPath();
    ctx.roundRect(padX, textBlockTopY, barWidth, textBlockHeight - baseUnit * 0.15, barWidth / 2);
    ctx.fill();
    ctx.restore();

    // Gambar Teks Informasi Instansi, Tanggal, dan Alamat
    let textCursorY = textBlockTopY + instansiFontSize * 0.45;
    const textStartX = padX + barWidth + barTextGap;
    // Batas lebar teks agar tidak bertabrakan dengan brand di kanan bawah
    const maxTextWidth = W - textStartX - padX - baseUnit * 6.5;

    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    // Shadow halus untuk keterbacaan ekstra
    ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
    ctx.shadowBlur = baseUnit * 0.25;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = baseUnit * 0.08;

    textLines.forEach((line, idx) => {
      ctx.font = `${line.weight} ${line.size}px ${fontStack}`;
      ctx.fillStyle = line.color;

      // Potong teks dengan elipsis jika terlalu panjang melebihi lebar layar
      let displayText = line.text;
      if (ctx.measureText(displayText).width > maxTextWidth && maxTextWidth > 100) {
        while (
          displayText.length > 3 &&
          ctx.measureText(displayText + '...').width > maxTextWidth
        ) {
          displayText = displayText.slice(0, -1);
        }
        displayText += '...';
      }

      ctx.fillText(displayText, textStartX, textCursorY);
      textCursorY += idx === 0 ? lineSpacing * 1.05 : lineSpacing * 0.95;
    });
    ctx.restore();

    // 6. Bagian Kanan Bawah: Identitas "Timemark" & "Camera" (bisa dikustomisasi)
    if (settings.showBrand && (data.brandTop.trim() || data.brandBottom.trim())) {
      ctx.save();
      const brandRightX = W - padX;
      const brandBottomY = textBlockTopY + textBlockHeight - baseUnit * 0.22;

      const brandTopSize = baseUnit * 1.08;
      const brandBottomSize = baseUnit * 0.88;

      ctx.textAlign = 'right';
      ctx.textBaseline = 'bottom';
      ctx.shadowColor = 'rgba(0, 0, 0, 0.8)';
      ctx.shadowBlur = baseUnit * 0.25;

      // Baris bawah ("Camera")
      if (data.brandBottom.trim()) {
        ctx.font = `600 ${brandBottomSize}px ${fontStack}`;
        ctx.fillStyle = 'rgba(255, 255, 255, 0.82)';
        ctx.fillText(data.brandBottom.trim(), brandRightX, brandBottomY);
      }

      // Baris atas ("Timemark") dengan aksen kuning pada huruf awal / keseluruhan tajam
      if (data.brandTop.trim()) {
        const topY = data.brandBottom.trim()
          ? brandBottomY - brandBottomSize * 1.15
          : brandBottomY;
        ctx.font = `800 ${brandTopSize}px ${fontStack}`;
        ctx.fillStyle = '#FFFFFF';
        ctx.fillText(data.brandTop.trim(), brandRightX, topY);
      }
      ctx.restore();
    }
  }, [
    imageObj,
    showOriginal,
    data,
    settings,
    customLogoObj,
    getFormattedTime,
    getFormattedDate,
  ]);

  // Jalankan render ulang setiap kali data atau pengaturan berubah
  useEffect(() => {
    renderCanvas();
  }, [renderCanvas]);

  // Fungsi Download Foto Hasil Render Canvas dengan Resolusi Penuh
  const handleDownload = () => {
    const canvas = canvasRef.current;
    if (!canvas || !imageObj) return;

    // Pastikan render terbaru (dengan watermark aktif) digambar sebelum ekspor
    const wasOriginal = showOriginal;
    if (wasOriginal) {
      setShowOriginal(false);
    }

    setTimeout(() => {
      try {
        const ext = settings.exportFormat === 'image/png' ? 'png' : 'jpg';
        const dataUrl = canvas.toDataURL(
          settings.exportFormat,
          settings.exportQuality
        );
        const link = document.createElement('a');
        link.download = `${fileName || 'sekolah-rakyat-timestamp'}.${ext}`;
        link.href = dataUrl;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        showToast(`Foto berhasil diunduh dalam format ${ext.toUpperCase()} resolusi asli!`);
      } catch (err) {
        showToast('Gagal mengunduh foto. Silakan coba lagi.');
      }
    }, 50);
  };

  // Reset pengaturan desain ke default
  const resetSettings = () => {
    setSettings({
      scale: 1.0,
      position: 'bottom',
      bgOpacity: 0.85,
      boxOpacity: 0.90,
      accentColor: '#FACC15',
      fontFamily: 'sans-serif',
      dateFormat: 'full',
      timeFormat: '24h',
      showLogo: true,
      showVerified: true,
      showBrand: true,
      exportFormat: 'image/jpeg',
      exportQuality: 0.95,
    });
    showToast('Pengaturan desain dikembalikan ke awal.');
  };

  // Drag & Drop handlers
  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };
  const handleDragLeave = () => setIsDragging(false);
  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFileChange(file);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-amber-400 selection:text-slate-950">
      {/* Notifikasi Toast */}
      {notification && (
        <div className="fixed bottom-5 right-5 z-50 flex items-center gap-2.5 bg-slate-900 border border-amber-400/50 text-white px-4 py-3 rounded-xl shadow-2xl animate-bounce">
          <CheckCircle2 className="w-5 h-5 text-amber-400 shrink-0" />
          <span className="text-sm font-medium">{notification}</span>
        </div>
      )}

      {/* 1. HEADER APLIKASI */}
      <header className="sticky top-0 z-30 bg-slate-900/90 backdrop-blur-md border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {/* Ikon Logo Sekolah Rakyat Baru */}
            <div className="w-10 h-10 rounded-xl bg-white flex items-center justify-center shadow-md border border-slate-300 shrink-0 p-1">
              <svg viewBox="0 0 100 100" className="w-full h-full text-slate-950" fill="none">
                <path d="M8 38 L44 10 L78 35" stroke="currentColor" strokeWidth="5.5" strokeLinecap="round" strokeLinejoin="round" />
                <text x="43" y="47" textAnchor="middle" fill="currentColor" fontSize="17" fontWeight="900" fontFamily="Comic Sans MS, Trebuchet MS, sans-serif">Sekolah</text>
                <path d="M43 51 Q48 56 53 51" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" />
                <text x="42" y="69" textAnchor="middle" fill="currentColor" fontSize="17" fontWeight="900" fontFamily="Comic Sans MS, Trebuchet MS, sans-serif">Rakyat</text>
                <path d="M5 83 Q25 73 43 84 Q61 73 80 81" stroke="currentColor" strokeWidth="5" strokeLinecap="round" />
                <path d="M4 89 Q24 80 43 91 Q62 80 82 88" stroke="currentColor" strokeWidth="5.5" strokeLinecap="round" />
                <g transform="translate(87, 46) rotate(8)">
                  <rect x="-4.5" y="-28" width="9" height="42" rx="3" fill="currentColor" />
                  <polygon points="-5,16 5,16 6.5,24 0,35 -6.5,24" fill="currentColor" />
                  <circle cx="0" cy="24" r="1.4" fill="#FFFFFF" />
                </g>
              </svg>
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base sm:text-lg font-bold tracking-tight text-white">
                  Sekolah Rakyat <span className="text-amber-400">Timestamp</span>
                </h1>
                <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold bg-amber-400/15 text-amber-300 border border-amber-400/30">
                  Official Doc Generator
                </span>
              </div>
              <p className="text-xs text-slate-400 hidden sm:block">
                Generator Watermark & Timestamp Dokumentasi Kegiatan Resmi
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold bg-slate-800 hover:bg-slate-700 text-slate-100 border border-slate-700 transition cursor-pointer"
            >
              <Upload className="w-4 h-4 text-amber-400" />
              <span>Unggah Foto</span>
            </button>

            <button
              onClick={handleDownload}
              disabled={!imageObj}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs sm:text-sm font-bold bg-amber-400 hover:bg-amber-300 text-slate-950 shadow-lg shadow-amber-400/20 transition disabled:opacity-50 cursor-pointer"
            >
              <Download className="w-4 h-4" />
              <span>Download Foto</span>
            </button>
          </div>
        </div>
      </header>

      {/* KONTEN UTAMA (2 KOLOM DESKTOP, 1 KOLOM MOBILE) */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          
          {/* KOLOM KIRI: AREA UPLOAD & PREVIEW FOTO DENGAN TIMESTAMP (7 Kolom di Desktop) */}
          <div className="lg:col-span-7 flex flex-col gap-4 lg:sticky lg:top-22">
            {/* Toolbar Kontrol Preview */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 px-2.5 py-1 bg-slate-800 rounded-lg">
                  <Camera className="w-3.5 h-3.5 text-amber-400" />
                  Live Canvas Preview
                </span>
                {imageObj && (
                  <span className="text-xs text-slate-400 hidden sm:inline">
                    Resolusi Asli: <strong className="text-slate-200">{imageObj.naturalWidth || imageObj.width} × {imageObj.naturalHeight || imageObj.height} px</strong>
                  </span>
                )}
              </div>

              <div className="flex items-center gap-2">
                {/* Tombol Bandingkan Sebelum & Sesudah */}
                <button
                  type="button"
                  onMouseDown={() => setShowOriginal(true)}
                  onMouseUp={() => setShowOriginal(false)}
                  onMouseLeave={() => setShowOriginal(false)}
                  onTouchStart={() => setShowOriginal(true)}
                  onTouchEnd={() => setShowOriginal(false)}
                  onClick={() => setShowOriginal(!showOriginal)}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition cursor-pointer ${
                    showOriginal
                      ? 'bg-amber-400 text-slate-950'
                      : 'bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700'
                  }`}
                  title="Klik untuk melihat foto sebelum diberi timestamp"
                >
                  <Eye className="w-3.5 h-3.5" />
                  <span>{showOriginal ? 'Mode: Foto Asli' : 'Bandingkan Asli'}</span>
                </button>

                {/* Tombol Ganti Foto */}
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition cursor-pointer"
                >
                  <ImageIcon className="w-3.5 h-3.5 text-amber-400" />
                  <span>Ganti</span>
                </button>

                {/* Tombol Hapus Foto */}
                {imageSrc && (
                  <button
                    type="button"
                    onClick={() => {
                      setImageSrc(null);
                      setImageObj(null);
                      showToast('Foto dihapus dari area kerja.');
                    }}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 transition cursor-pointer"
                    title="Hapus Foto"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            </div>

            {/* Area Canvas Preview / Dropzone Upload */}
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`relative rounded-2xl overflow-hidden border-2 transition-all bg-slate-900/80 shadow-2xl flex items-center justify-center min-h-[340px] sm:min-h-[440px] ${
                isDragging
                  ? 'border-amber-400 bg-amber-400/5'
                  : 'border-slate-800'
              }`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/jpg,image/png,image/webp"
                onChange={(e) => handleFileChange(e.target.files?.[0])}
                className="hidden"
              />

              {imageObj ? (
                <div className="w-full flex flex-col items-center justify-center bg-black/40 p-2 sm:p-3">
                  <canvas
                    ref={canvasRef}
                    className="max-w-full max-h-[72vh] w-auto h-auto rounded-lg shadow-xl object-contain"
                  />
                  {showOriginal && (
                    <div className="absolute top-4 left-4 bg-black/80 text-amber-400 border border-amber-400/40 px-3 py-1 rounded-full text-xs font-bold">
                      PREVIEW FOTO ASLI (TANPA TIMESTAMP)
                    </div>
                  )}
                </div>
              ) : (
                <div
                  onClick={() => fileInputRef.current?.click()}
                  className="p-8 sm:p-12 text-center cursor-pointer flex flex-col items-center max-w-md"
                >
                  <div className="w-16 h-16 rounded-2xl bg-amber-400/10 border border-amber-400/30 flex items-center justify-center mb-4">
                    <Upload className="w-8 h-8 text-amber-400" />
                  </div>
                  <h3 className="text-lg font-bold text-white mb-1">
                    Unggah Foto Dokumentasi Kegiatan
                  </h3>
                  <p className="text-sm text-slate-400 mb-5">
                    Seret & lepas foto ke sini atau klik untuk memilih dari perangkat Anda. Mendukung format JPG, JPEG, PNG, dan WEBP.
                  </p>
                  <span className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold bg-amber-400 text-slate-950 hover:bg-amber-300 transition shadow-lg">
                    <ImageIcon className="w-4 h-4" />
                    Pilih Foto dari Perangkat
                  </span>
                </div>
              )}
            </div>

            {/* Panel Ekspor & Tombol Download Utama */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="flex flex-wrap items-center gap-3 w-full sm:w-auto">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                    Format Unduhan
                  </label>
                  <div className="flex rounded-xl bg-slate-950 p-1 border border-slate-800">
                    <button
                      type="button"
                      onClick={() => setSettings({ ...settings, exportFormat: 'image/jpeg' })}
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold transition cursor-pointer ${
                        settings.exportFormat === 'image/jpeg'
                          ? 'bg-amber-400 text-slate-950'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      JPG (Standar)
                    </button>
                    <button
                      type="button"
                      onClick={() => setSettings({ ...settings, exportFormat: 'image/png' })}
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold transition cursor-pointer ${
                        settings.exportFormat === 'image/png'
                          ? 'bg-amber-400 text-slate-950'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      PNG (Lossless)
                    </button>
                  </div>
                </div>

                <div className="flex-1 sm:w-44">
                  <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                    Nama File Output
                  </label>
                  <input
                    type="text"
                    value={fileName}
                    onChange={(e) => setFileName(e.target.value)}
                    placeholder="nama-file-foto"
                    className="w-full px-3 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                  />
                </div>
              </div>

              <button
                type="button"
                onClick={handleDownload}
                disabled={!imageObj}
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded-xl text-sm font-extrabold bg-gradient-to-r from-amber-400 to-yellow-500 hover:from-amber-300 hover:to-yellow-400 text-slate-950 shadow-xl shadow-amber-500/20 transition transform active:scale-[0.99] disabled:opacity-50 cursor-pointer"
              >
                <Download className="w-5 h-5" />
                <span>Download Foto Hasil</span>
              </button>
            </div>
          </div>

          {/* KOLOM KANAN: PANEL PENGATURAN INFORMASI & DESAIN WATERMARK (5 Kolom di Desktop) */}
          <div className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
            {/* Tab Navigasi Panel Pengaturan */}
            <div className="grid grid-cols-2 border-b border-slate-800 bg-slate-950/60 p-1.5 gap-1.5">
              <button
                type="button"
                onClick={() => setActiveTab('data')}
                className={`flex items-center justify-center gap-2 py-2.5 px-3 rounded-xl text-xs sm:text-sm font-bold transition cursor-pointer ${
                  activeTab === 'data'
                    ? 'bg-amber-400 text-slate-950 shadow-md'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800/60'
                }`}
              >
                <MapPin className="w-4 h-4" />
                <span>Data Timestamp</span>
              </button>

              <button
                type="button"
                onClick={() => setActiveTab('design')}
                className={`flex items-center justify-center gap-2 py-2.5 px-3 rounded-xl text-xs sm:text-sm font-bold transition cursor-pointer ${
                  activeTab === 'design'
                    ? 'bg-amber-400 text-slate-950 shadow-md'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800/60'
                }`}
              >
                <Sliders className="w-4 h-4" />
                <span>Desain Watermark</span>
              </button>
            </div>

            {/* ISI TAB 1: PENGATURAN INFORMASI TANGGAL, JAM, LOKASI & INSTANSI */}
            {activeTab === 'data' && (
              <div className="p-5 space-y-4">
                {/* Tombol Sinkronisasi Waktu Perangkat */}
                <div className="flex items-center justify-between bg-slate-950 border border-slate-800 rounded-xl p-3">
                  <div className="flex items-center gap-2.5">
                    <Clock className="w-4 h-4 text-amber-400 shrink-0" />
                    <div>
                      <p className="text-xs font-bold text-white">Waktu & Tanggal Otomatis</p>
                      <p className="text-[11px] text-slate-400">Ambil langsung dari jam perangkat</p>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={syncDeviceTime}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold bg-amber-400/15 hover:bg-amber-400/25 text-amber-300 border border-amber-400/30 transition cursor-pointer"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    <span>Gunakan Sekarang</span>
                  </button>
                </div>

                {/* Nama Instansi */}
                <div>
                  <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-1.5">
                    <Building2 className="w-3.5 h-3.5 text-amber-400" />
                    Nama Instansi / Sekolah
                  </label>
                  <input
                    type="text"
                    value={data.instansi}
                    onChange={(e) => setData({ ...data, instansi: e.target.value })}
                    className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm font-bold text-white uppercase focus:outline-none focus:border-amber-400"
                    placeholder="SRT 1 KAB PASURUAN"
                  />
                </div>

                {/* Hari & Tanggal + Jam (Kalender & Pemilih Waktu) */}
                <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
                  <div className="sm:col-span-3">
                    <label className="flex items-center justify-between text-xs font-semibold text-slate-300 mb-1.5">
                      <span className="flex items-center gap-1.5">
                        <Calendar className="w-3.5 h-3.5 text-amber-400" />
                        Pilih Hari & Tanggal (Kalender)
                      </span>
                    </label>
                    <input
                      type="date"
                      value={data.tanggalIso}
                      onChange={handleCalendarDateChange}
                      className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-amber-400 [color-scheme:dark] cursor-pointer"
                    />
                    <p className="mt-1 text-[11px] text-amber-300/90 font-medium">
                      Tampilan: {data.tanggal}
                    </p>
                  </div>

                  <div className="sm:col-span-2">
                    <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-1.5">
                      <Clock className="w-3.5 h-3.5 text-amber-400" />
                      Pilih Jam
                    </label>
                    <input
                      type="time"
                      value={data.jam}
                      onChange={(e) => setData({ ...data, jam: e.target.value })}
                      className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm font-bold text-amber-300 focus:outline-none focus:border-amber-400 [color-scheme:dark] cursor-pointer"
                    />
                    <p className="mt-1 text-[11px] text-slate-400">
                      Format {settings.timeFormat === '24h' ? '24 Jam' : '12 Jam'}
                    </p>
                  </div>
                </div>

                {/* Nama Lokasi / Jalan / Desa / Kecamatan */}
                <div>
                  <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-1.5">
                    <MapPin className="w-3.5 h-3.5 text-amber-400" />
                    Nama Lokasi (Dusun, Desa, Kecamatan)
                  </label>
                  <input
                    type="text"
                    value={data.lokasi}
                    onChange={(e) => setData({ ...data, lokasi: e.target.value })}
                    className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-amber-400"
                    placeholder="Murjati, Lajuk, Kec. Gondang Wetan"
                  />
                </div>

                {/* Kabupaten/Provinsi & Kode Pos */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="sm:col-span-2">
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Kabupaten dan Provinsi
                    </label>
                    <input
                      type="text"
                      value={data.kabProv}
                      onChange={(e) => setData({ ...data, kabProv: e.target.value })}
                      className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-amber-400"
                      placeholder="Pasuruan, Jawa Timur"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Kode Pos
                    </label>
                    <input
                      type="text"
                      value={data.kodePos}
                      onChange={(e) => setData({ ...data, kodePos: e.target.value })}
                      className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-amber-400"
                      placeholder="67174"
                    />
                  </div>
                </div>

                {/* Status Verifikasi & Identitas Kanan Bawah */}
                <div className="pt-2 border-t border-slate-800 space-y-3">
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div>
                      <label className="flex items-center gap-1 text-xs font-semibold text-slate-300 mb-1.5">
                        <ShieldCheck className="w-3.5 h-3.5 text-amber-400" />
                        Status Verifikasi
                      </label>
                      <input
                        type="text"
                        value={data.statusVerified}
                        onChange={(e) => setData({ ...data, statusVerified: e.target.value })}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs font-semibold text-amber-300 focus:outline-none focus:border-amber-400"
                        placeholder="Verified"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                        Label Kanan (Atas)
                      </label>
                      <input
                        type="text"
                        value={data.brandTop}
                        onChange={(e) => setData({ ...data, brandTop: e.target.value })}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                        placeholder="Timemark"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                        Label Kanan (Bawah)
                      </label>
                      <input
                        type="text"
                        value={data.brandBottom}
                        onChange={(e) => setData({ ...data, brandBottom: e.target.value })}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                        placeholder="Camera"
                      />
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* ISI TAB 2: PENGATURAN DESAIN & KOMPOSISI WATERMARK */}
            {activeTab === 'design' && (
              <div className="p-5 space-y-5">
                {/* Ukuran Timestamp & Transparansi */}
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-xs font-semibold mb-1.5">
                      <span className="text-slate-300">Ukuran Timestamp (Skala Proporsional)</span>
                      <span className="text-amber-400 font-bold">{Math.round(settings.scale * 100)}%</span>
                    </div>
                    <input
                      type="range"
                      min="0.65"
                      max="1.45"
                      step="0.05"
                      value={settings.scale}
                      onChange={(e) => setSettings({ ...settings, scale: parseFloat(e.target.value) })}
                      className="w-full accent-amber-400 cursor-pointer"
                    />
                  </div>

                  <div>
                    <div className="flex justify-between text-xs font-semibold mb-1.5">
                      <span className="text-slate-300">Transparansi Background Gelap</span>
                      <span className="text-amber-400 font-bold">{Math.round(settings.bgOpacity * 100)}%</span>
                    </div>
                    <input
                      type="range"
                      min="0.2"
                      max="1.0"
                      step="0.05"
                      value={settings.bgOpacity}
                      onChange={(e) => setSettings({ ...settings, bgOpacity: parseFloat(e.target.value) })}
                      className="w-full accent-amber-400 cursor-pointer"
                    />
                  </div>

                  <div>
                    <div className="flex justify-between text-xs font-semibold mb-1.5">
                      <span className="text-slate-300">Opasitas Kotak Jam (Cokelat Kehitaman)</span>
                      <span className="text-amber-400 font-bold">{Math.round(settings.boxOpacity * 100)}%</span>
                    </div>
                    <input
                      type="range"
                      min="0.4"
                      max="1.0"
                      step="0.05"
                      value={settings.boxOpacity}
                      onChange={(e) => setSettings({ ...settings, boxOpacity: parseFloat(e.target.value) })}
                      className="w-full accent-amber-400 cursor-pointer"
                    />
                  </div>
                </div>

                {/* Posisi Watermark & Warna Aksen */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-3 border-t border-slate-800">
                  <div>
                    <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-2">
                      <Layout className="w-3.5 h-3.5 text-amber-400" />
                      Posisi Watermark
                    </label>
                    <div className="grid grid-cols-2 gap-2">
                      <button
                        type="button"
                        onClick={() => setSettings({ ...settings, position: 'bottom' })}
                        className={`py-2 px-3 rounded-xl text-xs font-bold border transition cursor-pointer ${
                          settings.position === 'bottom'
                            ? 'bg-amber-400/15 border-amber-400 text-amber-300'
                            : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'
                        }`}
                      >
                        Bawah (Standar)
                      </button>
                      <button
                        type="button"
                        onClick={() => setSettings({ ...settings, position: 'top' })}
                        className={`py-2 px-3 rounded-xl text-xs font-bold border transition cursor-pointer ${
                          settings.position === 'top'
                            ? 'bg-amber-400/15 border-amber-400 text-amber-300'
                            : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'
                        }`}
                      >
                        Atas Foto
                      </button>
                    </div>
                  </div>

                  <div>
                    <label className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-2">
                      <Palette className="w-3.5 h-3.5 text-amber-400" />
                      Warna Aksen & Garis
                    </label>
                    <div className="flex items-center gap-2">
                      {['#FACC15', '#F59E0B', '#38BDF8', '#4ADE80', '#FFFFFF'].map((clr) => (
                        <button
                          key={clr}
                          type="button"
                          onClick={() => setSettings({ ...settings, accentColor: clr })}
                          style={{ backgroundColor: clr }}
                          className={`w-7 h-7 rounded-full border-2 transition cursor-pointer ${
                            settings.accentColor === clr
                              ? 'border-white scale-110 shadow-md'
                              : 'border-slate-700 opacity-80 hover:opacity-100'
                          }`}
                          title={clr}
                        />
                      ))}
                      <input
                        type="color"
                        value={settings.accentColor}
                        onChange={(e) => setSettings({ ...settings, accentColor: e.target.value })}
                        className="w-7 h-7 rounded-lg bg-transparent border-0 cursor-pointer"
                        title="Pilih warna kustom"
                      />
                    </div>
                  </div>
                </div>

                {/* Jenis Font & Format Tanggal/Jam */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-3 border-t border-slate-800">
                  <div>
                    <label className="flex items-center gap-1 text-xs font-semibold text-slate-300 mb-1.5">
                      <Type className="w-3.5 h-3.5 text-amber-400" />
                      Jenis Font
                    </label>
                    <select
                      value={settings.fontFamily}
                      onChange={(e) => setSettings({ ...settings, fontFamily: e.target.value })}
                      className="w-full px-2.5 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                    >
                      <option value="sans-serif">Modern Sans</option>
                      <option value="monospace">Digital Mono</option>
                      <option value="serif">Formal Serif</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Format Tanggal
                    </label>
                    <select
                      value={settings.dateFormat}
                      onChange={(e) => setSettings({ ...settings, dateFormat: e.target.value })}
                      className="w-full px-2.5 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                    >
                      <option value="full">Lengkap (Hari, Tgl)</option>
                      <option value="short">Singkat (DD/MM/YYYY)</option>
                      <option value="iso">ISO (YYYY-MM-DD)</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Format Jam
                    </label>
                    <select
                      value={settings.timeFormat}
                      onChange={(e) => setSettings({ ...settings, timeFormat: e.target.value })}
                      className="w-full px-2.5 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-amber-400"
                    >
                      <option value="24h">24 Jam (08:32)</option>
                      <option value="12h">12 Jam (AM/PM)</option>
                    </select>
                  </div>
                </div>

                {/* Toggle Aktif/Nonaktif Elemen Watermark */}
                <div className="space-y-2.5 pt-3 border-t border-slate-800">
                  <label className="flex items-center justify-between p-2.5 rounded-xl bg-slate-950 border border-slate-800 cursor-pointer">
                    <span className="text-xs font-semibold text-slate-200">
                      Tampilkan Logo Sekolah Rakyat (Outline)
                    </span>
                    <input
                      type="checkbox"
                      checked={settings.showLogo}
                      onChange={(e) => setSettings({ ...settings, showLogo: e.target.checked })}
                      className="w-4 h-4 accent-amber-400 rounded cursor-pointer"
                    />
                  </label>

                  <label className="flex items-center justify-between p-2.5 rounded-xl bg-slate-950 border border-slate-800 cursor-pointer">
                    <span className="text-xs font-semibold text-slate-200">
                      Tampilkan Tanda Verified (Centang Kuning)
                    </span>
                    <input
                      type="checkbox"
                      checked={settings.showVerified}
                      onChange={(e) => setSettings({ ...settings, showVerified: e.target.checked })}
                      className="w-4 h-4 accent-amber-400 rounded cursor-pointer"
                    />
                  </label>

                  <label className="flex items-center justify-between p-2.5 rounded-xl bg-slate-950 border border-slate-800 cursor-pointer">
                    <span className="text-xs font-semibold text-slate-200">
                      Tampilkan Label Identitas Kanan Bawah
                    </span>
                    <input
                      type="checkbox"
                      checked={settings.showBrand}
                      onChange={(e) => setSettings({ ...settings, showBrand: e.target.checked })}
                      className="w-4 h-4 accent-amber-400 rounded cursor-pointer"
                    />
                  </label>
                </div>

                {/* Ganti Logo Outline Sekolah Rakyat (Opsional) */}
                <div className="pt-3 border-t border-slate-800 flex items-center justify-between gap-2">
                  <div>
                    <p className="text-xs font-bold text-slate-200">Ganti Logo Outline (Opsional)</p>
                    <p className="text-[11px] text-slate-400">Otomatis dikonversi ke monokrom hitam-putih</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <input
                      ref={logoInputRef}
                      type="file"
                      accept="image/*"
                      onChange={handleLogoUpload}
                      className="hidden"
                    />
                    {customLogoObj && (
                      <button
                        type="button"
                        onClick={() => setCustomLogoObj(null)}
                        className="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white cursor-pointer"
                      >
                        Default
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => logoInputRef.current?.click()}
                      className="px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-800 hover:bg-slate-700 text-amber-300 border border-slate-700 cursor-pointer"
                    >
                      Unggah Logo
                    </button>
                  </div>
                </div>

                {/* Tombol Reset Pengaturan */}
                <div className="pt-2">
                  <button
                    type="button"
                    onClick={resetSettings}
                    className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-xl text-xs font-semibold bg-slate-800/80 hover:bg-slate-800 text-slate-300 border border-slate-700 transition cursor-pointer"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Reset Pengaturan Desain ke Awal</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}