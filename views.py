from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Job
from .serializers import JobSerializer, JobCreateSerializer


@api_view(['GET'])
def job_list(request):
    jobs = Job.objects.filter(is_deleted=False)
    if request.user.is_authenticated and not request.user.is_superuser:
        jobs = jobs.filter(created_by=request.user)
    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def job_detail(request, pk):
    jobs = Job.objects.filter(pk=pk, is_deleted=False)
    if request.user.is_authenticated and not request.user.is_superuser:
        jobs = jobs.filter(created_by=request.user)
    try:
        job = jobs.get()
    except Job.DoesNotExist:
        return Response({'error': 'Job not found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = JobSerializer(job)
    return Response(serializer.data)


@api_view(['POST'])
def job_create(request):
    serializer = JobCreateSerializer(data=request.data)
    if serializer.is_valid():
        job = serializer.save()
        if request.user and request.user.is_authenticated:
            job.created_by = request.user
            job.updated_by = request.user
            job.save(update_fields=['created_by', 'updated_by'])
        return Response(JobSerializer(job).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
