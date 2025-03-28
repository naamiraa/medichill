from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('userprofile', '0006_alter_customuser_user_type'),
    ]

    operations = [
        migrations.AlterField(
            model_name='customuser',
            name='gambar',
            field=models.URLField(blank=True, default='https://i.ibb.co.com/czzv9rR/image.jpg', max_length=500, null=True),
        ),
    ]
