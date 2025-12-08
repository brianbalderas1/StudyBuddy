from django.db import models

class Course(models.Model):
    code = models.CharField(max_length=16, unique=True)   
    title = models.CharField(max_length=200)
    department = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return f"{self.code} — {self.title}"

class Section(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="sections")
    term = models.CharField(max_length=32)                
    section_number = models.CharField(max_length=8)       
    instructor = models.CharField(max_length=120, blank=True)

    class Meta:
        unique_together = ("course", "term", "section_number")

    def __str__(self):
        return f"{self.course.code} {self.term} (Sec {self.section_number})"
