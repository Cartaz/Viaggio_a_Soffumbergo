// Game mode, synthetic driving laboratory and HUD, split from LabVehicle.cpp.
#include "LabGameMode.h"
#include "LabMaps.h"
#include "LabVehicle.h"
#include "SoffumbergoFootMouse.h"
#include "CircuitTerrainWorld.h"
#include "EngineUtils.h"
#include "Chaos/TriangleMeshImplicitObject.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerStart.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/BodySetup.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TimerManager.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#endif

void ALidarDrivingHUD::DrawHUD() {
 Super::DrawHUD();
 if(!Canvas||!GEngine)return;
 const float Scale=FMath::Clamp(Canvas->SizeX/1920.f,0.8f,2.f);
 const bool Terrain=SoffumbergoIsGeographicMap(GetWorld());
 const bool Driving=SoffumbergoIsDrivingMap(GetWorld());
 const bool Walking=Cast<ASoffumbergoFootMouse>(GetOwningPawn())!=nullptr;
 DrawText(Walking?TEXT("Esplorazione a piedi - prototipo"):Driving?TEXT("Viaggio a Soffumbergo - percorso in collaudo"):Terrain?TEXT("Valle di Soffumbergo - terreno di prova"):TEXT("Laboratorio di guida"),FLinearColor::White,24*Scale,20*Scale,GEngine->GetMediumFont(),Scale);
 DrawText(Walking?TEXT("WASD: cammina   Mouse: guarda   E: rientra vicino alla Yaris   Esc: esci"):TEXT("W/S: avanti/indietro   A/D: sterzo   Spazio: freno   C: vista   E: scendi da fermo   R: riparti   Esc: esci"),FLinearColor::White,24*Scale,53*Scale,GEngine->GetSmallFont(),1.2f*Scale);
 if(!Walking) if(const auto* Pawn=GetOwningPawn()) DrawText(FString::Printf(TEXT("%.0f km/h"),Pawn->GetVelocity().Size()*0.036),FLinearColor::White,24*Scale,82*Scale,GEngine->GetMediumFont(),Scale);
 if(Terrain) DrawText(Driving?TEXT("Percorso in collaudo. Ambiente ancora in costruzione."):TEXT("Strada e borgo in costruzione. Stai guidando sul terreno rilevato."),FLinearColor(1,0.82f,0.45f),24*Scale,Canvas->SizeY-48*Scale,GEngine->GetSmallFont(),1.2f*Scale);
 if(const auto* Pawn=GetOwningPawn())for(TActorIterator<ACircuitTerrainWorld> It(GetWorld());It;++It) {
  if(!It->IsAreaReady(Pawn->GetActorLocation()))DrawText(TEXT("Caricamento del terreno..."),FLinearColor::White,24*Scale,115*Scale,GEngine->GetMediumFont(),Scale);
  break;
 }
}
ALabGameMode::ALabGameMode() { DefaultPawnClass=(FParse::Param(FCommandLine::Get(),TEXT("CircuitTerrainSurvey"))||FParse::Param(FCommandLine::Get(),TEXT("CircuitRoadSurvey")))?nullptr:ALabVehicle::StaticClass();HUDClass=ALidarDrivingHUD::StaticClass(); }
AActor* ALabGameMode::ChoosePlayerStart_Implementation(AController* Player) {
 // A native stop test with bad itinerary data must end visibly, not start from the default PlayerStart.
 auto FailTestStart=[this,Player](const TCHAR* Reason)->AActor* {
  UE_LOG(LogTemp,Error,TEXT("CIRCUIT_TEST_START failed: %s"),Reason);
  FPlatformMisc::RequestExitWithStatus(false,3);
  return this->Super::ChoosePlayerStart_Implementation(Player);
 };
 int32 TestStop=-1;
 if(SoffumbergoIsDrivingMap(GetWorld())&&FParse::Value(FCommandLine::Get(),TEXT("CircuitTestStop="),TestStop)&&TestStop>=0) {
  FString Json;TSharedPtr<FJsonObject> Data;
  if(!FFileHelper::LoadFileToString(Json,*(FPaths::ProjectContentDir()/TEXT("Data/circuit_itinerary.json")))||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Data))
   return FailTestStart(TEXT("missing or unreadable Data/circuit_itinerary.json"));
  {
   const auto& Stops=Data->GetArrayField(TEXT("stops"));
   if(!Stops.IsValidIndex(TestStop)||Stops[TestStop]->Type!=EJson::Object)return FailTestStart(*FString::Printf(TEXT("stop=%d outside stops (%d)"),TestStop,Stops.Num()));
   for(TActorIterator<APlayerStart> It(GetWorld());It;++It){
    const auto Stop=Stops[TestStop]->AsObject();const auto& P=Stop->GetArrayField(TEXT("position_cm"));
    if(P.Num()<3)return FailTestStart(*FString::Printf(TEXT("invalid position_cm for stop=%d"),TestStop));
    FVector Position(P[0]->AsNumber(),P[1]->AsNumber(),P[2]->AsNumber());double Yaw=Stop->GetNumberField(TEXT("arrival_yaw_rad"));
    const bool Approach=FParse::Param(FCommandLine::Get(),TEXT("CircuitTestApproach"));
    if(Approach) {
     const auto& Points=Data->GetArrayField(TEXT("points_cm"));const int32 Index=FMath::Max(0,Stop->GetIntegerField(TEXT("index"))-20);
     if(!Points.IsValidIndex(Index+1)||Points[Index]->AsArray().Num()<3||Points[Index+1]->AsArray().Num()<2)
      return FailTestStart(*FString::Printf(TEXT("approach index %d outside points_cm (%d)"),Index,Points.Num()));
     const auto& A=Points[Index]->AsArray();const auto& B=Points[Index+1]->AsArray();
     Position=FVector(A[0]->AsNumber(),A[1]->AsNumber(),A[2]->AsNumber());Yaw=FMath::Atan2(B[1]->AsNumber()-A[1]->AsNumber(),B[0]->AsNumber()-A[0]->AsNumber());
    }
    It->GetRootComponent()->SetMobility(EComponentMobility::Movable);const bool Set=It->SetActorLocationAndRotation(Position+FVector(0,0,45),FRotator(0,FMath::RadiansToDegrees(Yaw),0));
    UE_LOG(LogTemp,Display,TEXT("CIRCUIT_TEST_START stop=%d approach=%d applied=%d position=%s yaw=%g"),TestStop,Approach,Set,*It->GetActorLocation().ToString(),It->GetActorRotation().Yaw);return *It;
   }
   return FailTestStart(TEXT("no PlayerStart in the driving map"));
  }
 }
 return Super::ChoosePlayerStart_Implementation(Player);
}
void ALabGameMode::BeginPlay() {
 Super::BeginPlay();
 if(SoffumbergoIsGeographicMap(GetWorld())) {
  UE_LOG(LogTemp,Display,TEXT("LIDAR_GAME: using saved Landscape; synthetic laboratory disabled"));
  return;
 }
 UStaticMesh* Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
 UMaterialInterface* LabGround=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/LabGround.LabGround"));
 auto* Asphalt=NewObject<UPhysicalMaterial>(this);Asphalt->Friction=1;Asphalt->Restitution=0;
 auto Box=[&](FVector At,FVector Size,FRotator Rotation=FRotator::ZeroRotator) {
  auto* Actor=GetWorld()->SpawnActor<AStaticMeshActor>(At,Rotation);
  Actor->GetStaticMeshComponent()->SetStaticMesh(Cube);
  if(LabGround) Actor->GetStaticMeshComponent()->SetMaterial(0,LabGround);
  Actor->SetActorScale3D(Size/100.); Actor->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
  Actor->GetStaticMeshComponent()->SetPhysMaterialOverride(Asphalt);
  return Actor;
 };
 Box(FVector(0,0,-20),FVector(200000,200000,40));
 // Separate obstacle lane; metric 20m circle has no steering/rollover triggers.
 FString TestName;FParse::Value(FCommandLine::Get(),TEXT("LabTest="),TestName);
 float LaneY=TestName==TEXT("T5")?0:1000;
 float RampDeg=FMath::RadiansToDegrees(0.16f);FParse::Value(FCommandLine::Get(),TEXT("LabRampDeg="),RampDeg);
 Box(FVector(4000,LaneY,144.5),FVector(2000,800,30),FRotator(RampDeg,0,0));
 for(int I=0;I<6;++I) Box(FVector(1200+I*150,LaneY,3),FVector(30,800,6));
 Box(FVector(800,LaneY-76,6),FVector(40,40,12));
 auto* Slippery=NewObject<UPhysicalMaterial>(this);Slippery->Friction=0.3f;
 Box(FVector(4000,-2000,0.5),FVector(3000,1000,1))->GetStaticMeshComponent()->SetPhysMaterialOverride(Slippery);
 for(int I=0;I<80;++I) {
  float Angle=I*2*PI/80;
  Box(FVector(2000*FMath::Cos(Angle),2000*FMath::Sin(Angle),0.5),FVector(15,30,1))->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 }
 auto* Sun=GetWorld()->SpawnActor<ADirectionalLight>(FVector(0,0,1000),FRotator(-40,-30,0));
 Cast<UDirectionalLightComponent>(Sun->GetLightComponent())->SetIntensity(50000);
 auto* Exposure=GetWorld()->SpawnActor<APostProcessVolume>();Exposure->bUnbound=true;
 Exposure->Settings.bOverride_AutoExposureMethod=true;Exposure->Settings.AutoExposureMethod=AEM_Manual;
 Exposure->Settings.bOverride_AutoExposureApplyPhysicalCameraExposure=true;Exposure->Settings.AutoExposureApplyPhysicalCameraExposure=false;
 Exposure->Settings.bOverride_AutoExposureBias=true;Exposure->Settings.AutoExposureBias=-13.f;
 GetWorld()->SpawnActor<ASkyAtmosphere>();
 auto* Sky=GetWorld()->SpawnActor<ASkyLight>();Sky->GetLightComponent()->SetRealTimeCaptureEnabled(true);
 if(!FParse::Param(FCommandLine::Get(),TEXT("nullrhi"))) {
  if(auto* Scenery=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Imported/CartoonScenery.CartoonScenery"))) {
   auto* SceneActor=GetWorld()->SpawnActor<AStaticMeshActor>();
   SceneActor->GetStaticMeshComponent()->SetStaticMesh(Scenery);
   SceneActor->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  }
 }
 if(FParse::Param(FCommandLine::Get(),TEXT("LabTerrainCheck"))) {
 GetWorld()->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateLambda([this]() {
  auto Report=MakeShared<FJsonObject>();
  auto SaveReport=[Report]() {
   FString Json;FJsonSerializer::Serialize(Report,TJsonWriterFactory<>::Create(&Json));
   FFileHelper::SaveStringToFile(Json,*(FPaths::ProjectDir()/TEXT("../results/unreal_terrain_check.json")));
   UE_LOG(LogTemp,Display,TEXT("TERRAIN_CHECK %s"),*Json);
  };
  auto* Terrain=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Imported/ValleCrop.ValleCrop"));
  if(Terrain) {
#if WITH_EDITOR
   // Fixed-time tests may finish before asynchronous static-mesh compilation does.
   TArray<UStaticMesh*> MeshesToFinish{Terrain};
   FStaticMeshCompilingManager::Get().FinishCompilation(MeshesToFinish);
#endif
   auto* Body=Terrain->GetBodySetup();
   Report->SetBoolField(TEXT("had_cooked_data_flag"),Body->bHasCookedCollisionData);
   Report->SetBoolField(TEXT("never_cook_flag"),Body->bNeverNeedsCookedCollisionData);
   Report->SetBoolField(TEXT("has_triangle_source"),Terrain->ContainsPhysicsTriMeshData(true));
   Body->CollisionTraceFlag=CTF_UseComplexAsSimple;Body->bDoubleSidedGeometry=true;
   Body->bHasCookedCollisionData=true;Body->bNeverNeedsCookedCollisionData=false;
   Body->InvalidatePhysicsData();
   Body->CreatePhysicsMeshesAsync(FOnAsyncPhysicsCookFinished::CreateLambda([this,Terrain,Report,SaveReport,Body](bool Success) {
   Report->SetBoolField(TEXT("async_collision_cook_success"),Success);
   Report->SetNumberField(TEXT("cooked_triangle_meshes"),Body->TriMeshGeometries.Num());
   Report->SetStringField(TEXT("collision_build_scale"),Body->BuildScale3D.ToString());
   if(Body->TriMeshGeometries.Num()) {
    auto ShapeBounds=Body->TriMeshGeometries[0]->BoundingBox();
    Report->SetStringField(TEXT("cooked_bounds_min_cm"),FVector(ShapeBounds.Min()).ToString());
    Report->SetStringField(TEXT("cooked_bounds_max_cm"),FVector(ShapeBounds.Max()).ToString());
   }
   FVector Origin(20000,20000,10000);
   auto* Actor=GetWorld()->SpawnActor<AStaticMeshActor>(Origin,FRotator::ZeroRotator);
   // This actor is spawned after BeginPlay: a Static component rejects SetStaticMesh.
   Actor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
   bool Assigned=Actor->GetStaticMeshComponent()->SetStaticMesh(Terrain);
   Report->SetBoolField(TEXT("mesh_assigned"),Assigned&&Actor->GetStaticMeshComponent()->GetStaticMesh()==Terrain);
   Actor->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
   Actor->SetActorEnableCollision(true);
   Actor->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
   Actor->GetStaticMeshComponent()->SetCollisionResponseToAllChannels(ECR_Block);
   Actor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Static);
   Actor->GetStaticMeshComponent()->RecreatePhysicsState();
   Report->SetNumberField(TEXT("actor_x_cm"),Actor->GetActorLocation().X);
   Report->SetNumberField(TEXT("actor_y_cm"),Actor->GetActorLocation().Y);
   Report->SetNumberField(TEXT("actor_z_cm"),Actor->GetActorLocation().Z);
   // Scene queries must wait until the new body has entered the physics broadphase.
   FTimerHandle TerrainQueryDelay;
   GetWorld()->GetTimerManager().SetTimer(TerrainQueryDelay,FTimerDelegate::CreateLambda([this,Terrain,Report,SaveReport,Actor,Origin]() {
   auto* TerrainComponent=Actor->GetStaticMeshComponent();
   Report->SetBoolField(TEXT("component_registered"),TerrainComponent->IsRegistered());
   Report->SetBoolField(TEXT("physics_state_created"),TerrainComponent->IsPhysicsStateCreated());
   Report->SetBoolField(TEXT("valid_body_instance"),TerrainComponent->GetBodyInstance()->IsValidBodyInstance());
   FBox PhysicalBounds=TerrainComponent->GetBodyInstance()->GetBodyBounds();
   Report->SetStringField(TEXT("body_world_bounds_min_cm"),PhysicalBounds.Min.ToString());
   Report->SetStringField(TEXT("body_world_bounds_max_cm"),PhysicalBounds.Max.ToString());
   FHitResult CenterHit;FCollisionQueryParams CenterQuery;CenterQuery.bTraceComplex=true;
   bool CenterHitFound=false;
   if(PhysicalBounds.IsValid&&TerrainComponent->GetBodyInstance()->IsValidBodyInstance()) {
    auto Center=PhysicalBounds.GetCenter();
    CenterHitFound=TerrainComponent->LineTraceComponent(CenterHit,FVector(Center.X,Center.Y,PhysicalBounds.Max.Z+1000),FVector(Center.X,Center.Y,PhysicalBounds.Min.Z-1000),CenterQuery);
   }
   Report->SetBoolField(TEXT("body_center_ray_hit"),CenterHitFound);
   FString Data;TSharedPtr<FJsonObject> Samples;
   int Hits=0,ComponentHits=0,ReverseHits=0,SampleCount=0;double MaximumError=0,MinimumNormalZ=1;
   bool Loaded=FFileHelper::LoadFileToString(Data,*(FPaths::ProjectDir()/TEXT("../private/terrain/test_samples.json")))&&FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Samples);
   Report->SetBoolField(TEXT("samples_loaded"),Loaded);
   if(Loaded) {
    SampleCount=Samples->GetArrayField(TEXT("samples")).Num();
    Report->SetNumberField(TEXT("samples_read"),SampleCount);
    for(const auto& Value:Samples->GetArrayField(TEXT("samples"))) {
     auto P=Value->AsObject();FVector Expected=Origin+FVector(P->GetNumberField(TEXT("x_cm")),P->GetNumberField(TEXT("y_cm")),P->GetNumberField(TEXT("z_cm")));
     FHitResult Hit;FCollisionQueryParams Query;Query.bTraceComplex=true;
     FHitResult Direct,Reverse;
     if(Actor->GetStaticMeshComponent()->LineTraceComponent(Direct,FVector(Expected.X,Expected.Y,20000),FVector(Expected.X,Expected.Y,5000),Query)) ++ComponentHits;
     if(GetWorld()->LineTraceSingleByChannel(Reverse,FVector(Expected.X,Expected.Y,5000),FVector(Expected.X,Expected.Y,20000),ECC_Visibility,Query)) ++ReverseHits;
     if(GetWorld()->LineTraceSingleByChannel(Hit,FVector(Expected.X,Expected.Y,20000),FVector(Expected.X,Expected.Y,5000),ECC_Visibility,Query)) {
      ++Hits;MaximumError=FMath::Max(MaximumError,FMath::Abs(Hit.ImpactPoint.Z-Expected.Z));MinimumNormalZ=FMath::Min(MinimumNormalZ,Hit.ImpactNormal.Z);
     }
    }
   }
   auto Bounds=Terrain->GetBounds();
   constexpr int32 ExpectedSamples=9; // Fixed terrain-check contract: a truncated sample file must not pass.
   Report->SetNumberField(TEXT("ray_hits"),Hits);Report->SetNumberField(TEXT("ray_expected"),ExpectedSamples);
   Report->SetNumberField(TEXT("component_ray_hits"),ComponentHits);Report->SetNumberField(TEXT("reverse_ray_hits"),ReverseHits);
   Report->SetBoolField(TEXT("actor_collision_enabled"),Actor->GetActorEnableCollision());
   Report->SetNumberField(TEXT("visibility_response"),Actor->GetStaticMeshComponent()->GetCollisionResponseToChannel(ECC_Visibility));
   Report->SetNumberField(TEXT("max_height_error_cm"),MaximumError);Report->SetNumberField(TEXT("minimum_up_normal_dot"),MinimumNormalZ);
   Report->SetNumberField(TEXT("extent_x_m"),Bounds.BoxExtent.X*2/100);Report->SetNumberField(TEXT("extent_y_m"),Bounds.BoxExtent.Y*2/100);
   Report->SetNumberField(TEXT("height_range_m"),Bounds.BoxExtent.Z*2/100);Report->SetNumberField(TEXT("render_lods"),Terrain->GetNumLODs());
   Report->SetBoolField(TEXT("passed"),SampleCount==ExpectedSamples&&Hits==ExpectedSamples&&MaximumError<0.1&&MinimumNormalZ>0);
   Report->SetStringField(TEXT("axes"),TEXT("UE X east,Y south,Z up; original ellipsoidal datum retained"));
   Report->SetBoolField(TEXT("road_surface_verified"),false);
   SaveReport();
   }),0.1f,false);
   }));
  } else {Report->SetBoolField(TEXT("passed"),false);SaveReport();}
 }));
 }
}
