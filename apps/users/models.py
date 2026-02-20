import bcrypt
from django.db import models


class UserManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset()
    
    def active(self):
        return self.get_queryset().filter(is_active=True)
    
    def create_user(self, email, password, first_name, last_name, patronymic='', role=None):
        if not email:
            raise ValueError('Email is required')
        if not password:
            raise ValueError('Password is required')
        
        user = self.model(
            email=email.lower(),
            first_name=first_name,
            last_name=last_name,
            patronymic=patronymic,
            role=role,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(models.Model):
    email = models.EmailField(unique=True, db_index=True)
    password_hash = models.CharField(max_length=128)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    patronymic = models.CharField(max_length=150, blank=True, default='')
    role = models.ForeignKey(
        'authorization.Role',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.email
    
    def set_password(self, raw_password):
        password_bytes = raw_password.encode('utf-8')
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
    
    def check_password(self, raw_password):
        password_bytes = raw_password.encode('utf-8')
        hash_bytes = self.password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)
    
    def soft_delete(self):
        self.is_active = False
        self.save(update_fields=['is_active', 'updated_at'])
    
    @property
    def full_name(self):
        parts = [self.last_name, self.first_name]
        if self.patronymic:
            parts.append(self.patronymic)
        return ' '.join(parts)
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_anonymous(self):
        return False
