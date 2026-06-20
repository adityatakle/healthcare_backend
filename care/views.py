from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Patient, Doctor, Mapping
# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):    
    data = request.data
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    email = data.get('email')
    password = data.get('password')

    if not first_name or not last_name or not email or not password:
        return Response({'error': 'first_name, last_name, email and password required.'}, status=400)
    try:
        validate_email(email)
    except ValidationError:
        return Response({'error': 'Not a email.'}, status=400)     
    if User.objects.filter(email=email).exists():
        return Response({'error': 'User with this email already exist.'}, status=400)
    User.objects.create(
        first_name=first_name,
        last_name=last_name,
        email=email,
        password=make_password(password)
    )
    return Response({'message':f'User created successfully for email: {email}'}, status=200)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    data = request.data
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return Response({'error':'email and password required.'}, status=400)
    try:
        user = User.objects.get(email=email)
        if user.check_password(password):
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token)}, status=200)
        else:
            return Response({'error': 'Invalid Credentials'}, status=400)
    except User.DoesNotExist:
        return Response({'error': 'Invalid Credentials'}, status=400)
    

@api_view(['POST', 'GET'])
@permission_classes([IsAuthenticated])
def manage_patients(request):
    if request.method == 'GET':
        patients = Patient.objects.filter(created_by=request.user)
        if patients:
            return Response([p.to_dict() for p in patients], status=200)
        else:
            return Response({'message': 'No patient yet.'})
        
    elif request.method == 'POST':
        data = request.data
        name = data.get('name')
        age = data.get('age')
        gender = data.get('gender')
        blood_group = data.get('blood_group')
        if not name or not age or not gender or not blood_group:
            return Response({'error':'name, age, gender, blood_group required.'}, status=400)
        if not str(age).isdigit():
            return Response({'error':'age should be an integer.'}, status=400)
        if gender not in ['M', 'F', 'O']:
            return Response({'error': 'gender should be M,F or O.'}, status=400)
        if len(blood_group) > 20:
            return Response({'error':'Blood group should have maximum 20 characters'}, status=400)
        patient = Patient.objects.create(
            name=name,
            age=age,
            gender=gender,
            blood_group=blood_group,
            created_by=request.user
        )
        return Response(patient.to_dict(), status=200)
        

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def patient_detail(request, id):
    try:
        patient = Patient.objects.get(pk=id)
    except Patient.DoesNotExist:
        return Response({'error':'Patient not found.'}, status=400)
    if request.method == 'GET':
        return Response(patient.to_dict(), status=200)

    if request.method == 'PUT':
        data = request.data
        name = data.get('name', patient.name)
        age = data.get('age', patient.age)
        gender = data.get('gender', patient.gender)
        blood_group = data.get('blood_group', patient.blood_group)
        if not str(age).isdigit():
            return Response({'error':'age should be an integer.'}, status=400)
        if gender not in ['M', 'F', 'O']:
            return Response({'error': 'gender should be M,F or O.'}, status=400)
        if len(blood_group) > 20:
            return Response({'error':'Blood group should have maximum 20 characters'}, status=400)
        patient.name = name
        patient.age = age
        patient.gender = gender
        patient.blood_group = blood_group
        patient.save()
        return Response(patient.to_dict(), status=200)
    if request.method == 'DELETE':
        deleted_patient = patient.to_dict()
        patient.delete()
        return Response({'message': f'Patient data deleted successfully.', 'deleted_data':deleted_patient}, status=200)

@api_view(['POST', 'GET'])
@permission_classes([IsAuthenticated])
def manage_doctors(request):
    if request.method == 'GET':
        doctors = Doctor.objects.all()
        if doctors:
            return Response([d.to_dict() for d in doctors], status=200)
        else:
            return Response({'message':'No doctor data.'}, status=200)

    if request.method == 'POST':
        data = request.data
        name = data.get('name')
        email = data.get('email')
        specialization = data.get('specialization')
        if not name or not email or not specialization:
            return Response({'error':'name, email and specialization is required.'}, status=400)
        try:
            validate_email(email)
        except ValidationError:
            return Response({'error': 'Not a email.'}, status=400)  
        if Doctor.objects.filter(email=email).exists():
            return Response({'error': 'Doctor with this email already exist.'}, status=400)
        doctor = Doctor.objects.create(
            name=name,
            email=email,
            specialization=specialization,
            created_by=request.user
        )
        return Response(doctor.to_dict(), status=200)
    
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def doctor_detail(request, id):
    try:
        doctor = Doctor.objects.get(pk=id)
    except Doctor.DoesNotExist:
        return Response({'error':'Doctor does not exist.'}, status=400)
    if request.method == 'GET':
        return Response(doctor.to_dict(), status=200)
    
    if request.method == 'PUT':
        data = request.data
        name = data.get('name') or doctor.name
        email = data.get('email') or doctor.email
        specialization = data.get('specialization') or doctor.specialization
        try:
            validate_email(email)
        except ValidationError:
            return Response({'error': 'Not a email.'})
        if Doctor.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'error':'Doctor with this email already exist'}, status=400)
        doctor.name = name
        doctor.email = email
        doctor.specialization = specialization
        doctor.save()
        return Response(doctor.to_dict(), status=200)
    
    if request.method == 'DELETE':
        doctor.delete()
        return Response({'message':'Doctor data deleted successfully.'}, status=200)

@api_view(['POST', 'GET'])
@permission_classes([IsAuthenticated])
def manage_mappings(request):
    if request.method == 'GET':
        mappings = Mapping.objects.all()
        if mappings:
            return Response([m.to_dict() for m in mappings], status=200)
        else:
            return Response({'message':'No mappings yet.'}, status=200)
    if request.method == 'POST':
        data = request.data
        patient_id = data.get('patient_id')
        doctor_id = data.get('doctor_id')
        if not patient_id or not doctor_id:
            return Response({'error': 'Doctor id and patient id is required.'}, status=400)
        if not (str(patient_id).isdigit() and str(doctor_id).isdigit()):
            return Response({'error': 'Patient id and Doctor id should be a digit.'}, status=400)
        if not Patient.objects.filter(pk=patient_id).exists() and Doctor.objects.filter(pk=doctor_id).exists():
            return Response({'error':'Patient does not exist.'}, status=400)
        elif not Doctor.objects.filter(pk=doctor_id).exists() and Patient.objects.filter(pk=patient_id).exists():
            return Response({'error': 'Doctor does not exist.'}, status=400)
        elif not Doctor.objects.filter(pk=doctor_id).exists() and not Patient.objects.filter(pk=patient_id).exists():
            return Response({'error': 'Patient and Doctor does not exist.'}, status=400)
        patient = Patient.objects.get(pk=patient_id)
        doctor = Doctor.objects.get(pk=doctor_id)
        if Mapping.objects.filter(patient=patient ,doctor=doctor).exists():
            return Response({'error': 'Mapping with this data already exist.'}, status=400)
        mapping = Mapping.objects.create(
            patient=patient,
            doctor=doctor
        )
        return Response({'message': 'Mapping successfully created.'}, status=200)

@api_view(['GET','DELETE'])
@permission_classes([IsAuthenticated]) 
def mapping_detail(request, id):
    if request.method == 'GET':
        if not str(id).isdigit() or not Patient.objects.filter(pk=id).exists():
            return Response({'error':'Patient id invalid.'}, status=400)
        patient = Patient.objects.get(pk=id) 
        if not Mapping.objects.filter(patient=patient).exists():
            return Response({'message':'No doctor assigned to this patient yet.'}, status=400)
        mappings = Mapping.objects.filter(patient=patient)
        return Response([m.to_dict() for m in mappings], status=200)
    
    if request.method == 'DELETE':
        if not str(id).isdigit() or not Mapping.objects.filter(pk=id):
            return Response({'error': 'Id is invalid.'}, status=400)
        mapping = Mapping.objects.get(pk=id)
        deleted_mapping = mapping.to_dict()
        mapping.delete()
        return Response({'message':f'Mappping deleted successfully.', 'deleted_data':deleted_mapping}, status=200)