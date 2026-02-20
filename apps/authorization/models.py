from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default='')
    
    class Meta:
        db_table = 'roles'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class BusinessElement(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default='')
    
    class Meta:
        db_table = 'business_elements'
        ordering = ['code']
    
    def __str__(self):
        return f'{self.code} - {self.name}'


class AccessRoleRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='access_rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='access_rules')
    
    read_permission = models.BooleanField(default=False, help_text='Can read own objects')
    read_all_permission = models.BooleanField(default=False, help_text='Can read all objects')
    create_permission = models.BooleanField(default=False, help_text='Can create objects')
    update_permission = models.BooleanField(default=False, help_text='Can update own objects')
    update_all_permission = models.BooleanField(default=False, help_text='Can update all objects')
    delete_permission = models.BooleanField(default=False, help_text='Can delete own objects')
    delete_all_permission = models.BooleanField(default=False, help_text='Can delete all objects')
    
    class Meta:
        db_table = 'access_roles_rules'
        unique_together = ['role', 'element']
        ordering = ['role__name', 'element__code']
    
    def __str__(self):
        return f'{self.role.name} -> {self.element.code}'
    
    def has_permission(self, action, is_owner=False):
        permission_map = {
            'read': ('read_permission', 'read_all_permission'),
            'create': ('create_permission', 'create_permission'),
            'update': ('update_permission', 'update_all_permission'),
            'delete': ('delete_permission', 'delete_all_permission'),
        }
        
        if action not in permission_map:
            return False
        
        own_perm, all_perm = permission_map[action]
        
        if getattr(self, all_perm, False):
            return True
        
        if is_owner and getattr(self, own_perm, False):
            return True
        
        return False
