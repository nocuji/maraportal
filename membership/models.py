from django.db import models

class Application(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    # Pemohon
    category = models.CharField(max_length=50, blank=True)
    branch_type = models.CharField(max_length=4)

    branch_name = models.CharField(max_length=100, blank=True)
    branch_code = models.CharField(max_length=50, blank=True)
    full_name = models.CharField(max_length=200)
    ic_no = models.CharField(max_length=20)

    RELATIONSHIP_CHOICES = (
        ("BAPA", "Bapa"),
        ("IBU", "Ibu"),
        ("PENJAGA", "Penjaga"),
    )
    relationship_with_student = models.CharField(
        max_length=20, 
        choices=RELATIONSHIP_CHOICES, 
        blank=True,
        verbose_name="Hubungan dengan Pelajar"
    )

    GENDER_CHOICES = (
        ("L", "Lelaki"),
        ("P", "Perempuan"),
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)

    MARITAL_CHOICES = (
        ("BERKAHWIN", "Berkahwin"),
        ("BERCERAI", "Bercerai"),
        ("BAPAIBUTUNGGAL", "Bapa/Ibu Tunggal"),
    )
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES)

    birth_date = models.DateField(null=True, blank=True)

    STATE_CHOICES = (
        ("JOHOR", "Johor"),
        ("KEDAH", "Kedah"),
        ("KELANTAN", "Kelantan"),
        ("MELAKA", "Melaka"),
        ("NEGERI_SEMBILAN", "Negeri Sembilan"),
        ("PAHANG", "Pahang"),
        ("PERAK", "Perak"),
        ("PERLIS", "Perlis"),
        ("PULAU_PINANG", "Pulau Pinang"),
        ("SABAH", "Sabah"),
        ("SARAWAK", "Sarawak"),
        ("SELANGOR", "Selangor"),
        ("TERENGGANU", "Terengganu"),
        ("W_P_KUALA_LUMPUR", "W.P. Kuala Lumpur"),
        ("W_P_LABUAN", "W.P. Labuan"),
        ("W_P_PUTRAJAYA", "W.P. Putrajaya"),
        ("LAIN_LAIN", "Lain Lain"),
    )
    state_of_birth = models.CharField(
        max_length=50, 
        choices=STATE_CHOICES, 
        blank=True,
        verbose_name="Negeri Kelahiran Ahli"
    )

    RACE_CHOICES = (
        ("MELAYU", "Melayu"),
        ("CINA", "Cina"),
        ("INDIA", "India"),
        ("BUMIPUTERA_SABAH","Bumiputera Sabah"),
        ("BUMIPUTERA_SARAWAK", "Bumiputera Sarawak"),
        ("LAIN", "Lain-lain"),
    )
    race = models.CharField(max_length=20, choices=RACE_CHOICES, blank=True)

    # Address fields split
    address_line1 = models.CharField(max_length=255, verbose_name="Alamat 1", blank=True)
    address_line2 = models.CharField(max_length=255, verbose_name="Alamat 2", blank=True)
    postcode = models.CharField(max_length=10, verbose_name="Poskod", blank=True)
    city = models.CharField(max_length=100, verbose_name="Bandar", blank=True)
    state = models.CharField(
        max_length=50, 
        choices=STATE_CHOICES, 
        verbose_name="Negeri", 
        blank=True
    )
    
    # occupation = models.CharField(max_length=100, blank=True) # Deprecated
    OCCUPATION_STATUS_CHOICES = (
        ("PEKERJA_KERAJAAN", "Pekerja Kerajaan"),
        ("PEKERJA_SWASTA", "Pekerja Swasta"),
        ("BEKERJA_SENDIRI", "Bekerja Sendiri"),
        ("PESARA", "Pesara"),
        ("TIDAK_BEKERJA", "Tidak Bekerja"),
    )
    occupation_status = models.CharField(
        max_length=50,
        choices=OCCUPATION_STATUS_CHOICES,
        blank=True,
        verbose_name="Status Pekerjaan"
    )

    phone_mobile = models.CharField(max_length=20, blank=True)
    phone_home = models.CharField(max_length=20, blank=True)
    phone_office = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    # Maklumat Proksi (Ganti Pasangan)
    has_proxy = models.BooleanField(default=False, verbose_name="Ada Proksi?")
    
    proxy_name = models.CharField(max_length=200, blank=True, verbose_name="Nama Proksi")
    proxy_relationship = models.CharField(
        max_length=20, 
        choices=RELATIONSHIP_CHOICES, 
        blank=True,
        verbose_name="Hubungan dengan Pelajar"
    )
    proxy_ic = models.CharField(max_length=20, blank=True, verbose_name="No. KP Proksi")
    proxy_birth_date = models.DateField(null=True, blank=True, verbose_name="Tarikh Lahir Proksi")
    proxy_gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name="Jantina")
    proxy_race = models.CharField(max_length=20, choices=RACE_CHOICES, blank=True, verbose_name="Bangsa")
    
    # Proxy Address
    proxy_address_line1 = models.CharField(max_length=255, verbose_name="Alamat 1 (Proksi)", blank=True)
    proxy_address_line2 = models.CharField(max_length=255, verbose_name="Alamat 2 (Proksi)", blank=True)
    proxy_postcode = models.CharField(max_length=10, verbose_name="Poskod (Proksi)", blank=True)
    proxy_city = models.CharField(max_length=100, verbose_name="Bandar (Proksi)", blank=True)
    proxy_state = models.CharField(
        max_length=50, 
        choices=STATE_CHOICES, 
        verbose_name="Negeri (Proksi)", 
        blank=True
    )

    proxy_phone = models.CharField(max_length=20, blank=True, verbose_name="No. Tel Bimbit")
    proxy_email = models.EmailField(blank=True, verbose_name="Emel")
    proxy_phone_home = models.CharField(max_length=20, blank=True, verbose_name="No. Tel Rumah")
    proxy_occupation_status = models.CharField(
        max_length=50,
        choices=OCCUPATION_STATUS_CHOICES,
        blank=True,
        verbose_name="Status Pekerjaan"
    )
    proxy_phone_office = models.CharField(max_length=20, blank=True, verbose_name="No. Tel Pejabat")

    consent = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} ({self.ic_no})"

class ApplicantChild(models.Model):
    parent = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='children'
    )

    name = models.CharField(max_length=200)
    child_branch_type = models.CharField(max_length=50, blank=True, verbose_name="Jenis Cawangan")
    child_branch_name = models.CharField(max_length=100, blank=True, verbose_name="Nama Cawangan")
    child_maktab_no = models.CharField(max_length=50, blank=True, verbose_name="No. Maktab")
    level = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.name} (Child of {self.parent.full_name})"

class Branch(models.Model):
    kod_cawangan = models.CharField(max_length=50, primary_key=True)
    jenis_cawangan = models.CharField(max_length=4)
    nama_cawangan = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nama_cawangan} ({self.jenis_cawangan})"







