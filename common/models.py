
import uuid
from django.db import models
from django.utils import timezone
from django.db.models import F, JSONField, Max, Q
from django.contrib.postgres.indexes import GinIndex, PostgresIndex
from common.utils.json_serializer import CustomJsonEncoder
from typing import Any




class BaseModel(models.Model):
    """
    Abstract base model that provides created_at and updated_at timestamps
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    created_at = models.DateTimeField(db_index=True, default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True  
    
    def save(self, *args, **kwargs):
        """Override save to add any pre-save logic if needed"""
        # You can add custom logic here if needed
        super().save(*args, **kwargs)
    
    @property
    def age_in_seconds(self):
        """Utility method to get object age"""
        if self.created_at:
            return (timezone.now() - self.created_at).total_seconds()
        return None
    



class ModelWithMetadata(BaseModel):
    private_metadata = JSONField(
        blank=True, db_default={}, default=dict, encoder=CustomJsonEncoder
    )
    metadata = JSONField(
        blank=True, db_default={}, default=dict, encoder=CustomJsonEncoder
    )

    class Meta:
        indexes: list[PostgresIndex] = [
            GinIndex(fields=["private_metadata"], name="%(class)s_p_meta_idx"),
            GinIndex(fields=["metadata"], name="%(class)s_meta_idx"),
        ]
        abstract = True

    def get_value_from_private_metadata(self, key: str, default: Any = None) -> Any:
        return self.private_metadata.get(key, default)

    def store_value_in_private_metadata(self, items: dict):
        if not self.private_metadata:
            self.private_metadata = {}
        self.private_metadata.update(items)

    def clear_private_metadata(self):
        self.private_metadata = {}

    def delete_value_from_private_metadata(self, key: str) -> bool:
        if key in self.private_metadata:
            del self.private_metadata[key]
            return True
        return False

    def get_value_from_metadata(self, key: str, default: Any = None) -> Any:
        return self.metadata.get(key, default)

    def store_value_in_metadata(self, items: dict):
        if not self.metadata:
            self.metadata = {}
        self.metadata.update(items)

    def clear_metadata(self):
        self.metadata = {}

    def delete_value_from_metadata(self, key: str):
        if key in self.metadata:
            del self.metadata[key]


            


class SoftDeleteMixin(models.Model):
    deleted_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    
    class Meta:
        abstract = True
    
    def delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()