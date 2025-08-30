from django.db import models

class Movie(models.Model):
    TYPE_CHOICES = (
        ('movie', 'Movie'),
        ('tv_series', 'TV Series'),
        ('short', 'Short Film'),
        ('documentary', 'Documentary'),
    )

    title = models.CharField(max_length=255)
    original_title = models.CharField(max_length=255, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='movie')
    description = models.TextField(blank=True)
    release_year = models.PositiveIntegerField()
    release_date = models.DateField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField()
    poster = models.ImageField(upload_to='posters/', null=True, blank=True)
    trailer_url = models.URLField(blank=True)
    language = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    genres = models.ManyToManyField('Genre', related_name='movies')
    average_rating = models.FloatField(default=0.0)
    rating_count = models.PositiveIntegerField(default=0)
    review_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.release_year})"



class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Person(models.Model):
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='people/', null=True, blank=True)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class MovieCast(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='cast')
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    character_name = models.CharField(max_length=255, blank=True)  # optional

    def __str__(self):
        return f"{self.person.name} in {self.movie.title}"


class MovieCrew(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='crew')
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)  # e.g. Director, Writer, Editor

    def __str__(self):
        return f"{self.person.name} in {self.movie.title}"



