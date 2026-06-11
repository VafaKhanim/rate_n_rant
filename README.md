# 🎬 Rate n Rant — Sosial İzləyici Platforması

> Film və serial həvəskarları üçün yaradılmış sosial izləyici platforması.  
> IMDb-nin rating sistemi + Reddit-in müzakirə formatı + Letterboxd-un list funksionallığı — hamısı bir yerdə.

---

## 📖 Layihə Haqqında

**Rate n Rant** — istifadəçilərin izlədikləri film və serialları dəyərləndirə, rəy yaza, müzakirələrdə iştirak edə və şəxsi siyahılarını idarə edə biləcəyi çoxşaxəli sosial platformadır.

Əsas məqsəd — film və dizi izləyicilərini bir araya gətirmək, onların zövqlərinə uyğun yeni məzmun kəşf etmələrini və sosial qarşılıqlı əlaqəni təmin etməkdir.

---

## ✨ Əsas Funksionallıqlar

### 📝 Rəy və Dəyərləndirmə Sistemi
- 10 ballıq dəyərləndirmə (1–10 arası)
- Detallı rəy yazma imkanı
- Spoiler qoruma sistemi
- Rəylərə like/dislike funksionallığı
- Verified istifadəçi prioritet göstərilməsi

### 💬 Müzakirə Platforması
- Film və dizi əsaslı forum müzakirələri
- Cavablarda nested reply sistemi
- Upvote/Downvote mexanizmi
- Spoiler məzmunun avtomatik filtrasiyası
- Moderator nəzarəti və report sistemi

### 👥 Sosial Şəbəkə Funksiyaları
- İstifadəçi izləmə sistemi
- Profil statistikaları və aktivlik göstəriciləri
- Badge və nişan sistemi
- Verified istifadəçi statusu

### 📋 Şəxsi Təşkilat Alətləri
- Şəxsi watchlist (yalnız istifadəçiyə görünür)
- Public və private listlər yaratmaq
- List paylaşma və bəyənmə funksiyası
- Kurator tövsiyələri əsasında kəşf imkanı

### 🔔 Bildiriş Sistemi
- Real-time bildirişlər
- Rəylərə bəyənmə və cavab bildirişləri
- Müzakirələrdə cavab bildirişləri
- Badge qazanma bildirişləri

### 🛡 Təhlükəsizlik və Moderasiya
- Report sistemi — uyğunsuz məzmunun bildirilməsi
- Moderator paneli — bütün hesabatların idarəsi
- Rate limiting — spam və sui-istifadənin qarşısını almaq üçün API sorğularına limit

---

## 🔧 Rol və İcazə Sistemi

| Rol | İcazələr |
|---|---|
| **User** | Rəy, müzakirə, list funksionallıqları |
| **Curator** | Film məlumatları və xüsusi listlərin hazırlanması |
| **Moderator** | Məzmun moderasiyası və reportlara nəzarət |
| **Admin** | Sistemin tam idarəetməsi |

---

## 🏗 Texniki Arxitektura

| Komponent | Texnologiya |
|---|---|
| **Backend** | Python, Django 4.2, Django REST Framework |
| **Database** | SQLite (development) → PostgreSQL (production) |
| **Authentication** | JWT + email əsaslı təsdiq |
| **Rate Limiting** | DRF throttling |
| **Documentation** | Swagger / OpenAPI (`schema.yml`) |
| **Filtering** | django-filters |
| **Structure** | Modular App Architecture |

---

## 📁 Layihə Strukturu

```
rate_n_rant/
├── accounts/          # İstifadəçi autentifikasiyası, profil, badge, verified
├── core/              # Paylaşılan modellər, utilslər, permissions
├── discussions/       # Forum müzakirələri, nested reply, upvote/downvote
├── lists/             # Public/private listlər, kurator siyahıları
├── notifications/     # Real-time bildiriş sistemi
├── reviews/           # Rəy, dəyərləndirmə, like/dislike, spoiler
├── titles/            # Film/serial məlumatları
├── watchlists/        # Şəxsi izləmə siyahısı
├── rate_n_rant/       # Django layihə konfiqurasiyası
├── schema.yml         # OpenAPI sxemi
└── manage.py
```

---

## 🚀 Qurulum

```bash
# Repoyu klonla
git clone https://github.com/VafaKhanim/rate_n_rant.git
cd rate_n_rant

# Virtual mühit yarat
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Asılılıqları qur
pip install -r requirements.txt

# Migrasiyaları tətbiq et
python manage.py migrate

# Development serverini işə sal
python manage.py runserver
```

---

## 📚 API Dokumentasiyası

Swagger UI üzərindən bütün endpointləri tədqiq etmək mümkündür:

```
http://localhost:8000/api/schema/swagger-ui/
```

Alternativ olaraq `schema.yml` faylı birbaşa OpenAPI sxemini ehtiva edir.

---

## 💡 Dəyər Təklifi

- **Sosial qarşılıqlı əlaqə** — sadəcə rəy yazmaq deyil, həm də müzakirə və ünsiyyət
- **Keyfiyyətli məzmun** — kurator və moderator dəstəyi ilə təmiz ekosistem
- **Fərdiləşdirilmiş təcrübə** — şəxsi watchlist və listlərlə istifadəçi yönümlü platforma
- **Motivasiya və aktivlik** — badge və verified sistemi ilə iştirakın stimullaşdırılması

---

## 🛣 Yol Xəritəsi

- [ ] PostgreSQL-ə keçid (production)
- [ ] WebSocket əsaslı real-time bildirişlər
- [ ] TMDB/IMDb API inteqrasiyası (avtomatik film məlumatları)
- [ ] Tövsiyə mühərriki (ML əsaslı)
- [ ] Mobile app dəstəyi

---

## 📄 Lisenziya

Bu layihə MIT lisenziyası altında paylaşılır.
