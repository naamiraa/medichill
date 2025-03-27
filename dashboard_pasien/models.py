# from django.db import models
# from django.utils.timezone import now

# class Pasien(models.Model):
#     id_pasien = models.AutoField(primary_key=True)
#     nama = models.CharField(max_length=255)

#     def __str__(self):
#         return self.nama

#     @staticmethod
#     def create_dummy():
#         return Pasien.objects.create(nama="John Doe")

# class Dokter(models.Model):
#     nama = models.CharField(max_length=255)
#     spesialis = models.CharField(max_length=255)
#     foto_profile = models.URLField()

#     def __str__(self):
#         return self.nama

#     @staticmethod
#     def create_dummy():
#         return Dokter.objects.create(
#             nama="Dr. Smith",
#             spesialis="Kardiologi",
#             foto_profile="https://illustration"
#         )

# class Reservasi(models.Model):
#     id_reservasi = models.AutoField(primary_key=True)
#     id_dokter = models.ForeignKey(Dokter, on_delete=models.CASCADE, related_name='reservasi')
#     waktu = models.DateTimeField()
#     status = models.BooleanField(default=True)

#     def __str__(self):
#         return f"Reservasi {self.id_reservasi} - {'Aktif' if self.status else 'Tidak Aktif'}"

#     @staticmethod
#     def create_dummy(dokter):
#         reservasi_list = []
#         for i in range(3):
#             reservasi = Reservasi.objects.create(
#                 id_dokter=dokter,
#                 waktu=now(),
#                 status=True if i % 2 == 0 else False
#             )
#             reservasi_list.append(reservasi)
#         return reservasi_list

# class Obat(models.Model):
#     id_obat = models.AutoField(primary_key=True)
#     nama = models.CharField(max_length=255)
#     jenis = models.CharField(max_length=255)

#     def __str__(self):
#         return self.nama

#     @staticmethod
#     def create_dummy():
#         obat_list = []
#         for i in range(5):
#             obat = Obat.objects.create(nama=f"Obat {i+1}", jenis="Tablet")
#             obat_list.append(obat)
#         return obat_list

# class Diagnosis(models.Model):
#     id_diagnosis = models.AutoField(primary_key=True)
#     id_dokter = models.ForeignKey(Dokter, on_delete=models.CASCADE, related_name='diagnosis')
#     id_pasien = models.ForeignKey(Pasien, on_delete=models.CASCADE, related_name='diagnosis')
#     diagnosis = models.TextField()
#     ringkasan_pemeriksaan = models.TextField()
#     rencana_perawatan = models.TextField()
#     resep_obat = models.ManyToManyField(Obat, related_name='diagnosis')

#     def __str__(self):
#         return f"Diagnosis oleh {self.id_dokter.nama} untuk {self.id_pasien.nama}"

#     @staticmethod
#     def create_dummy(dokter, pasien, obat_list):
#         diagnosis = Diagnosis.objects.create(
#             id_dokter=dokter,
#             id_pasien=pasien,
#             diagnosis="Pasien mengalami tekanan darah tinggi.",
#             ringkasan_pemeriksaan="Tekanan darah 140/90, denyut nadi normal.",
#             rencana_perawatan="Diet rendah garam dan olahraga teratur."
#         )
#         diagnosis.resep_obat.set(obat_list)
#         return diagnosis