
import os
from google.cloud import compute_v1
import datetime

PROJECT_ID = os.getenv("GCP_PROJECT_ID", "teu-projeto-gcp")
ZONE = "europe-west1-b"
RETENTION_DAYS = 7

def cleanup_orphaned_disks(request):
    disk_client = compute_v1.DisksClient()
    snapshot_client = compute_v1.SnapshotsClient()
    
    # Listar todos os discos na zona
    request_disk = compute_v1.ListDisksRequest(project=PROJECT_ID, zone=ZONE)
    disks = disk_client.list(request=request_disk)
    
    cleaned_count = 0
    for disk in disks:
      
        if not disk.users and disk.status == "READY":
            # Verificar idade do disco
            creation_time = datetime.datetime.fromisoformat(disk.creation_timestamp.replace("Z", "+00:00"))
            days_old = (datetime.datetime.now(datetime.timezone.utc) - creation_time).days
            
            if days_old >= RETENTION_DAYS:
                print(f"Disco órfão encontrado: {disk.name} ({days_old} dias). A criar snapshot e a eliminar...")
                
                # 1. Criar Snapshot para segurança
                snapshot = compute_v1.Snapshot()
                snapshot.name = f"backup-{disk.name}-{datetime.date.today()}"
                snapshot.source_disk = disk.self_link
                
                op = snapshot_client.insert(project=PROJECT_ID, snapshot_resource=snapshot)
                op.result() # Aguardar conclusão
                
                # 2. Eliminar o disco órfão
                delete_request = compute_v1.DeleteDiskRequest(project=PROJECT_ID, zone=ZONE, disk=disk.name)
                disk_client.delete(request=delete_request)
                cleaned_count += 1

    return f"Limpeza concluída. {cleaned_count} discos órfãos processados.", 200