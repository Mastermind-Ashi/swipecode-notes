from django.db import models

# SUBJECT MODEL

class Subject(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# NOTE MODEL

class Note(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title