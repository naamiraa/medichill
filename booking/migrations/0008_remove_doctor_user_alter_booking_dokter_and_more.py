import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('booking', '0007_alter_patient_user'),
        ('userprofile', '0005_remove_doctorprofile_practice_hours_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='doctor',
            name='user',
        ),
        migrations.AlterField(
            model_name='booking',
            name='dokter',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='userprofile.doctorprofile'),
        ),
        migrations.RemoveField(
            model_name='patient',
            name='user',
        ),
        migrations.AlterField(
            model_name='booking',
            name='pasien',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='userprofile.patientprofile'),
        ),
        migrations.AlterField(
            model_name='booking',
            name='jam',
            field=models.CharField(max_length=5),
        ),
        migrations.AlterField(
            model_name='booking',
            name='nomor_antrian',
            field=models.CharField(blank=True, max_length=10),
        ),
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(default='Menunggu', max_length=20),
        ),
    ]
