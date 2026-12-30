"""Kaggle'da (T4) Gaussian Splatting eğitimi: önce ayarlar kısa yarışır, yalnız kazanan uzun eğitilir. Çıktı: sahne.ply, sonuc.json, ornek_*.jpg"""
import json, math, os, subprocess, sys, time
from pathlib import Path

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gsplat==1.5.3", "plyfile"], check=True)
import cv2, numpy as np, torch                                    # noqa: E402
import torch.nn.functional as Fn                                  # noqa: E402
from gsplat import rasterization                                  # noqa: E402
from gsplat.strategy import DefaultStrategy, MCMCStrategy                          # noqa: E402

ADIM = int(os.environ.get("ADIM", 15000))
SURE = 100 * 60                     # saniye: kota güvenliği için kesin sınır
EN_COK = 2_000_000                  # Gaussian sayısı
SH = 2
CIKTI = Path("/kaggle/working")
KOK = next(Path("/kaggle/input").rglob("kareler.json")).parent
dev = "cuda"
print(torch.__version__, torch.cuda.get_device_name(0), KOK, flush=True)
torch.manual_seed(0); np.random.seed(0)

M = json.loads((KOK / "kareler.json").read_text())
GEN, YUK, F, kare = M["W"], M["H"], M["F"], M["kareler"]
K = torch.tensor([[F, 0, GEN / 2], [0, F, YUK / 2], [0, 0, 1]], device=dev)[None]
maske = {m: torch.from_numpy(cv2.imread(str(KOK / m), 0) > 127) for m in {k["maske"] for k in kare}}
gor = [torch.from_numpy(cv2.cvtColor(cv2.imread(str(KOK / k["ad"])), cv2.COLOR_BGR2RGB)) for k in kare]
W = torch.tensor([k["w2c"] for k in kare], dtype=torch.float32, device=dev)
# MCMC'nin konum gürültüsü kovaryansla (ölçek^2) büyür ve ~1 birimlik sahnelere göre ayarlıdır. Metre biriminde
# noktalar yüzlerce metre savruluyordu; bu yüzden sahne eğitimde 1/10'a küçültülür, PLY yine metre yazılır.
KUCULT = 0.1
W[:, :3, 3] *= KUCULT
no = np.array([k["kare"] for k in kare])
sinav = np.isin(no, np.unique(no)[4::16])       # tüm yönleriyle ayrılan anlar: eğitimde hiç görülmez
egit, test = np.nonzero(~sinav)[0], np.nonzero(sinav)[0]
print(len(egit), "eğitim,", len(test), "sınav görünümü", flush=True)

z = np.load(KOK / "noktalar.npz")
xyz, rgb = torch.from_numpy(z["xyz"]).to(dev) * KUCULT, torch.from_numpy(z["rgb"]).float().to(dev) / 255


def komsu(x, k=4):
    d = torch.cat([torch.cdist(p, x).topk(k, largest=False).values[:, 1:].mean(1) for p in x.split(2000)])
    return d.clamp(0.005 * KUCULT, 0.3 * KUCULT)


MESAFE = torch.from_numpy(z["boy"]).to(dev) * KUCULT
an = {v: i for i, v in enumerate(np.unique(no))}
g = torch.exp(-(torch.arange(11.) - 5) ** 2 / 4.5); g = (g / g.sum()).to(dev)
pen = (g[:, None] * g[None])[None, None].repeat(3, 1, 1, 1)


def ssim(a, b):
    f = lambda x: Fn.conv2d(x, pen, padding=5, groups=3)
    ma, mb = f(a), f(b)
    va, vb, ab = f(a * a) - ma ** 2, f(b * b) - mb ** 2, f(a * b) - ma * mb
    return ((2 * ma * mb + 1e-4) * (2 * ab + 9e-4) / ((ma ** 2 + mb ** 2 + 1e-4) * (va + vb + 9e-4))).mean(1)


def hedef(i):
    return gor[i].to(dev).float() / 255, maske[kare[i]["maske"]].to(dev)


def ciz(P, i, sh):
    c, a, bilgi = rasterization(P["means"], Fn.normalize(P["quats"], dim=-1), P["scales"].exp(), P["opacities"].sigmoid(),
                                torch.cat([P["sh0"], P["shN"]], 1), W[i][None], K, GEN, YUK, sh_degree=sh, near_plane=.05 * KUCULT,
                                packed=True, render_mode="RGB")
    return c[0], bilgi


def psnr_olc(P, liste):
    """Sınav karesinin pozlaması bilinmez: tüm renkler için tek kazanç uydurulur (kayma yok: düz renk ödüllenmesin)."""
    son = []
    with torch.no_grad():
        for i in liste:
            y, m = hedef(int(i))
            c = ciz(P, int(i), SH)[0].clamp(0, 1)
            d = (c * ((c * y)[m].sum() / (c * c)[m].sum().clamp(min=1e-6))).clamp(0, 1)
            son.append((-10 * math.log10(((d - y)[m] ** 2).mean().item()), -10 * math.log10(((c - y)[m] ** 2).mean().item()), d, y * m[..., None]))
    return son


def egitim(ad, adim, mcmc=True, gurultu=5e4, pozlama=None, op_ceza=.01, sabit=False):
    """pozlama: None, 'serbest' (kazanç+kayma) veya 'kazanc' (yalnız kazanç, güçlü ceza)."""
    torch.manual_seed(0); np.random.seed(0)
    n, t0 = len(xyz), time.time()
    P = torch.nn.ParameterDict({
        "means": xyz.clone(), "scales": MESAFE.log()[:, None].repeat(1, 3), "quats": Fn.normalize(torch.randn(n, 4, device=dev)),
        "opacities": torch.logit(torch.full((n,), .7 if sabit else (.5 if mcmc else .1), device=dev)),
        "sh0": ((rgb - .5) / .28209479)[:, None], "shN": torch.zeros(n, (SH + 1) ** 2 - 1, 3, device=dev)}).to(dev)
    LR = {"means": 1.6e-4 * 3, "scales": 5e-3, "quats": 1e-3, "opacities": 5e-2, "sh0": 2.5e-3, "shN": 2.5e-3 / 20}
    opt = {k: torch.optim.Adam([{"params": P[k], "lr": lr, "name": k}], eps=1e-15) for k, lr in LR.items()}
    azalt = torch.optim.lr_scheduler.ExponentialLR(opt["means"], .01 ** (1 / max(adim, 15000)))
    poz = torch.nn.Parameter(torch.zeros(len(an), 2, 2, 3, device=dev))
    opt_poz = torch.optim.Adam([poz], lr=1e-3)
    if mcmc:
        strat = MCMCStrategy(cap_max=EN_COK, noise_lr=gurultu, refine_start_iter=500, refine_stop_iter=int(max(adim, 15000) * .8), refine_every=100)
        durum = strat.initialize_state()
    else:
        strat = DefaultStrategy(refine_start_iter=500, refine_stop_iter=int(max(adim, 15000) * .6), refine_every=100, reset_every=3000)
        durum = strat.initialize_state(scene_scale=3.0)
    if sabit:                                        # nokta ekleme/silme/savurma yok; yüzey yerinde kalır, konum yavaş öğrenir
        for h in opt["means"].param_groups:
            h["lr"] *= .2
        azalt = torch.optim.lr_scheduler.ExponentialLR(opt["means"], 1.)
    else:
        strat.check_sanity(P, opt)
    sira, iz = [], []
    for s in range(adim):
        if not sira:
            sira = list(np.random.permutation(egit))
        i = int(sira.pop())
        y, m = hedef(i)
        c, bilgi = ciz(P, i, min(s // 2000, SH))
        if not mcmc and not sabit:
            strat.step_pre_backward(P, opt, durum, s, bilgi)
        e = poz[an[no[i]], 0]
        if pozlama == "serbest":
            c = c * e[0].exp() + e[1]
        elif pozlama == "kazanc":
            c = c * e[0].mean().exp()
        ms = m[..., None].float()
        kayip = .8 * ((c - y).abs() * ms).sum() / (3 * ms.sum())
        kayip = kayip + .2 * (1 - (ssim((c * ms).permute(2, 0, 1)[None], (y * ms).permute(2, 0, 1)[None])[0] * m).sum() / m.sum())
        if mcmc and not sabit:
            kayip = kayip + op_ceza * P["opacities"].sigmoid().mean() + .01 * P["scales"].exp().mean() / KUCULT
        if pozlama:
            kayip = kayip + (.01 if pozlama == "kazanc" else 1e-3) * (e ** 2).mean()
        kayip.backward()
        for o in (*opt.values(), *([opt_poz] if pozlama else [])):
            o.step(); o.zero_grad(set_to_none=True)
        if sabit:
            pass
        elif mcmc:
            strat.step_post_backward(P, opt, durum, s, bilgi, lr=opt["means"].param_groups[0]["lr"])
        else:
            if len(P["means"]) < EN_COK or s % 100:
                strat.step_post_backward(P, opt, durum, s, bilgi, packed=True)
        azalt.step()
        if s and (s + 1) % 1250 == 0:
            q = psnr_olc(P, ara)
            iz.append(float(np.mean([v[0] for v in q])))
            yay = P["means"].detach()[::10].abs().quantile(.99, 0).cpu().numpy() / KUCULT
            print(f"ARA [{ad}] {s+1}: PSNR {iz[-1]:.2f} (ham {np.mean([v[1] for v in q]):.2f}) kayıp {kayip.item():.3f} sayı {len(P['means'])} "
                  f"yayılım {yay.round(0)} opaklık {P['opacities'].sigmoid().median().item():.3f} {time.time()-t0:.0f}s", flush=True)
            if time.time() - BAS > SURE or (len(iz) >= 5 and iz[-1] < max(iz) - 2.5):
                print("DURDURULDU", ad, flush=True); break
    return P, iz, s + 1


ara = test[::5]
BAS = time.time()
# Otopark yarışının kazananı; ışık kamerayla hareket ettiği için bir de kare başına parlaklık kazançlı hâli denenir
YARIS = {"sabit_yuzey": dict(sabit=True, pozlama="kazanc"), "klasik_yogun": dict(mcmc=False, pozlama="kazanc")}
puan = {}
for ad, ayar in YARIS.items():
    try:
        P, iz, _ = egitim(ad, 2500, **ayar)
        puan[ad] = iz[-1]
        del P; torch.cuda.empty_cache()
    except Exception as h:                                  # bir ayarın çökmesi diğerlerini durdurmasın
        print("HATA", ad, repr(h)[:300], flush=True)
print("YARIŞ:", {k: round(v, 2) for k, v in puan.items()}, flush=True)
kazanan = max(puan, key=puan.get)
if puan[kazanan] < 24.5:      # düz gri görüntü bile ~22-24 dB alıyor (sahne karanlık)
    (CIKTI / "sonuc.json").write_text(json.dumps({"yaris": puan, "durum": "hiçbiri yeterli değil"}))
    raise SystemExit("hiçbir ayar yeterli değil, uzun eğitim yapılmadı")
P, iz, s = egitim(kazanan, ADIM, **YARIS[kazanan])
t0 = BAS

with torch.no_grad():
    s_ = psnr_olc(P, test)
    psnr, ham = [q[0] for q in s_], [q[1] for q in s_]
    for j in range(0, len(test), max(1, len(test) // 12)):
        r = torch.cat([s_[j][3], s_[j][2]], 1)
        cv2.imwrite(str(CIKTI / f"ornek_{j:03d}.jpg"), cv2.cvtColor((r.cpu().numpy() * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    son = {"psnr_pozlama_duzeltilmis": float(np.mean(psnr)), "psnr_ham": float(np.mean(ham)), "psnr_en_dusuk": min(psnr),
           "gaussian": len(P["means"]), "adim": s, "kazanan": kazanan, "yaris": puan, "iz": iz, "sure_s": time.time() - t0,
           "bellek_gb": torch.cuda.max_memory_allocated() / 1e9, "merkez": M["merkez"]}
    print(son, flush=True)
    (CIKTI / "sonuc.json").write_text(json.dumps(son, indent=1))
    from plyfile import PlyData, PlyElement
    kol = [P["means"] / KUCULT, torch.zeros_like(P["means"]), P["sh0"][:, 0], P["shN"].transpose(1, 2).flatten(1),
           P["opacities"][:, None], P["scales"] - math.log(KUCULT), Fn.normalize(P["quats"], dim=-1)]
    ad = (["x", "y", "z", "nx", "ny", "nz"] + [f"f_dc_{i}" for i in range(3)] + [f"f_rest_{i}" for i in range(kol[3].shape[1])]
          + ["opacity"] + [f"scale_{i}" for i in range(3)] + [f"rot_{i}" for i in range(4)])
    v = torch.cat(kol, 1).cpu().numpy().astype(np.float32)
    e = np.empty(len(v), dtype=[(a, "f4") for a in ad])
    for i, a in enumerate(ad):
        e[a] = v[:, i]
    PlyData([PlyElement.describe(e, "vertex")]).write(str(CIKTI / "sahne.ply"))
