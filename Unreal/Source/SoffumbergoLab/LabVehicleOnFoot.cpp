// On-foot exploration (Uaua + Bombi) of ALabVehicle, split from
// LabVehicle.cpp. Same class; behaviour unchanged.
#include "LabVehicle.h"
#include "SoffumbergoFootMouse.h"
#include "SoffumbergoCompanionMouse.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "UnrealClient.h"

void ALabVehicle::TryExitOnFoot() {
 // The on-foot prototype is a manual, geographic-gameplay action. It must
 // never hijack automated native driving tests, benchmark runs or test inputs.
 if(!bGeographicScene||!bReadyForSimulation||bExploringOnFoot||
    bInputCheck||CircuitPilot||InputKeys.Num()||BenchmarkSeconds>0||
    bHoldingForTerrain) return;
 auto* PC=Cast<APlayerController>(GetController());
 if(!PC||GetMesh()->GetPhysicsLinearVelocity().Size()>25.f||
    GetMesh()->GetPhysicsAngularVelocityInRadians().Size()>0.25f) {
  UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_REJECT car moving or unpossessed"));
  return;
 }
 FCollisionQueryParams Query(SCENE_QUERY_STAT(SoffumbergoSafeExit),true);
 Query.AddIgnoredActor(this);
 // Driver's side first, passenger side fallback. Require a real walkable
 // ground hit plus space for the complete mouse capsule; never teleport the car.
 for(const float Side:{-1.f,1.f}) {
  const FVector SideCenter=GetActorLocation()+GetActorRightVector()*Side*175.f;
  FHitResult Floor;
  if(!GetWorld()->LineTraceSingleByChannel(Floor,SideCenter+FVector(0,0,180),
       SideCenter-FVector(0,0,360),ECC_Visibility,Query)||
       Floor.ImpactNormal.Z<0.72f||
       FMath::Abs(Floor.ImpactPoint.Z-GetActorLocation().Z)>180.f) continue;
  const FVector SpawnPoint=Floor.ImpactPoint+FVector(0,0,12.f);
  if(GetWorld()->OverlapBlockingTestByChannel(SpawnPoint,FQuat::Identity,
       ECC_Pawn,FCollisionShape::MakeCapsule(5.f,11.f),Query)) continue;
  FActorSpawnParameters Spawn;
  Spawn.Owner=this;
  Spawn.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding;
  auto* Explorer=GetWorld()->SpawnActor<ASoffumbergoFootMouse>(
       SpawnPoint,FRotator(0,GetActorRotation().Yaw,0),Spawn);
  if(!Explorer) continue;
  Explorer->SetParkedVehicle(this);
  // Find a second authentic surface position for Bombi. A failed candidate
  // never becomes a hidden or teleporting NPC.
  ASoffumbergoCompanionMouse* Companion=nullptr;
  for(const float Rearward:{-95.f,95.f,-145.f}) {
   const FVector Candidate=SideCenter+GetActorForwardVector()*Rearward;
   FHitResult CompanionFloor;
   if(!GetWorld()->LineTraceSingleByChannel(CompanionFloor,Candidate+FVector(0,0,180),
       Candidate-FVector(0,0,360),ECC_Visibility,Query)||
       CompanionFloor.ImpactNormal.Z<0.72f||
       FMath::Abs(CompanionFloor.ImpactPoint.Z-GetActorLocation().Z)>180.f)continue;
   const FVector CompanionSpawn=CompanionFloor.ImpactPoint+FVector(0,0,12.f);
   if(FVector::Dist2D(CompanionSpawn,SpawnPoint)<35.f||
      GetWorld()->OverlapBlockingTestByChannel(CompanionSpawn,FQuat::Identity,
         ECC_Pawn,FCollisionShape::MakeCapsule(5.f,11.f),Query))continue;
   FActorSpawnParameters FriendSpawn;
   FriendSpawn.Owner=this;
   FriendSpawn.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding;
   Companion=GetWorld()->SpawnActor<ASoffumbergoCompanionMouse>(
      CompanionSpawn,FRotator(0,GetActorRotation().Yaw,0),FriendSpawn);
   if(Companion)break;
  }
  if(!Companion) {
   Explorer->Destroy();
   UE_LOG(LogTemp,Warning,TEXT("SOFFUMBERGO_ON_FOOT_REJECT no safe ground for companion Bombi"));
   continue;
  }
  Companion->Follow(Explorer);
  WalkingCompanion=Companion;
  Gas=0;Braking=1;Steering=0;
  auto* M=CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
  M->SetThrottleInput(0);M->SetSteeringInput(0);M->SetBrakeInput(1);
  for(int32 Wheel=0;Wheel<M->GetNumWheels();++Wheel) {
   M->SetDriveTorque(0,Wheel);
   M->SetBrakeTorque(5000,Wheel);
  }
  bExploringOnFoot=true;
  for(const auto& MouseInCar:Occupants)if(MouseInCar)MouseInCar->SetVisibility(false,true);
  PC->Possess(Explorer);
  if(PC->GetPawn()!=Explorer) {
   bExploringOnFoot=false;
   for(const auto& MouseInCar:Occupants)if(MouseInCar)MouseInCar->SetVisibility(true,true);
   if(auto* Friend=WalkingCompanion.Get())Friend->Destroy();
   WalkingCompanion.Reset();
   Explorer->Destroy();
   return;
  }
  PC->SetControlRotation(FRotator(-12.f,GetActorRotation().Yaw,0));
  UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_EXIT safe_ground=%s side=%g"),*Floor.ImpactPoint.ToString(),Side);
  return;
 }
 UE_LOG(LogTemp,Warning,TEXT("SOFFUMBERGO_ON_FOOT_REJECT no collision-free walkable ground next to parked Yaris"));
}

void ALabVehicle::CompleteOnFootReturn(ASoffumbergoFootMouse* Explorer) {
 if(!bExploringOnFoot||!IsValid(Explorer)||!Explorer->IsAssociatedWith(this))return;
 auto* PC=Cast<APlayerController>(Explorer->GetController());
 if(!PC||PC->GetPawn()!=Explorer)return;
 // Reentry is local; never teleport the pawn or the physics-driven Yaris.
 const auto* Companion=WalkingCompanion.Get();
 if(!IsValid(Companion)||!Companion->HasLeader(Explorer)||
    FVector::Dist(Companion->GetActorLocation(),GetActorLocation())>320.f||
    !Companion->GetCharacterMovement()->IsMovingOnGround()||
    FVector::Dist(Explorer->GetActorLocation(),GetActorLocation())>300.f||
    GetMesh()->GetPhysicsLinearVelocity().Size()>50.f) {
  UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_REENTER_REJECT mouse or Bombi too far, airborne, or car moving"));
  return;
 }
 PC->Possess(this);
 if(PC->GetPawn()!=this)return;
 bExploringOnFoot=false;
 Gas=0;Braking=1;Steering=0;
 for(const auto& MouseInCar:Occupants)if(MouseInCar)MouseInCar->SetVisibility(true,true);
 if(auto* Friend=WalkingCompanion.Get())Friend->Destroy();
 WalkingCompanion.Reset();
 UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_REENTER successful with companion Bombi"));
 Explorer->Destroy();
}

void ALabVehicle::TickOnFootSmoke(float Delta) {
 if(!bOnFootSmokeTest||bFootSmokeReported||Delta<=0)return;
 FootSmokeTime+=Delta;
 auto* PC=GetWorld()->GetFirstPlayerController();
 if(FootSmokeTime>=4.f&&!bFootSmokeExited&&
    FootSmokeTime-FootSmokeLastAttempt>=1.0f&&bReadyForSimulation) {
  FootSmokeLastAttempt=FootSmokeTime;
  TryExitOnFoot();
  if(PC)if(auto* Mouse=Cast<ASoffumbergoFootMouse>(PC->GetPawn())) {
   FootSmokeMouse=Mouse;
   FootSmokeStart=Mouse->GetActorLocation();
   if(auto* Friend=WalkingCompanion.Get()) {
    bFootSmokeCompanionSpawned=Friend->HasLeader(Mouse);
    FootSmokeCompanionStart=Friend->GetActorLocation();
   }
   FootSmokeVehicleStart=GetActorLocation();
   FootSmokeStartDistance=FVector::Dist(FootSmokeStart,FootSmokeVehicleStart);
   FootSmokeExitAt=FootSmokeTime;
   bFootSmokeExited=true;
  }
 }
 if(auto* Mouse=FootSmokeMouse.Get()) {
  const double WalkSeconds=FootSmokeTime-FootSmokeExitAt;
  if(WalkSeconds<1.5) {
   Mouse->AddMovementInput(GetActorForwardVector(),1.f);
   if(!bFootSmokeScreenshotRequested&&WalkSeconds>=0.65&&
      !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"))) {
    FString ScreenshotFolder=FPaths::ProjectSavedDir();
    FParse::Value(FCommandLine::Get(),TEXT("LabOutput="),ScreenshotFolder);
    IFileManager::Get().MakeDirectory(*ScreenshotFolder,true);
    const FString Screenshot=ScreenshotFolder/TEXT("on_foot_midwalk.png");
    FScreenshotRequest::RequestScreenshot(Screenshot,false,false);
    bFootSmokeScreenshotRequested=true;
    UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_SCREENSHOT requested=%s"),*Screenshot);
   }
   // Diagnostic second view: expose the following Bombi behind Uaua.
   // This changes no regular user camera and is disabled for NullRHI.
   const bool Rendering=!FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
   if(Rendering&&PC&&WalkSeconds>=0.82&&!bFootSmokeReviewViewSet) {
    FootSmokePreviousView=PC->GetControlRotation();
    PC->SetControlRotation(FRotator(-17.f,FootSmokePreviousView.Yaw+145.f,0.f));
    bFootSmokeReviewViewSet=true;
   }
   if(Rendering&&PC&&WalkSeconds>=1.00&&bFootSmokeReviewViewSet&&
      !bFootSmokeReviewShotRequested) {
    FString Folder=FPaths::ProjectSavedDir();
    FParse::Value(FCommandLine::Get(),TEXT("LabOutput="),Folder);
    IFileManager::Get().MakeDirectory(*Folder,true);
    FScreenshotRequest::RequestScreenshot(Folder/TEXT("on_foot_companion_review.png"),false,false);
    bFootSmokeReviewShotRequested=true;
   }
   if(Rendering&&PC&&WalkSeconds>=1.28&&bFootSmokeReviewViewSet&&
      !bFootSmokeViewRestored) {
    PC->SetControlRotation(FootSmokePreviousView);
    bFootSmokeViewRestored=true;
   }
  } else if(!bFootSmokeReentered) {
   FootSmokeWalkDistance=FVector::Dist(FootSmokeStart,Mouse->GetActorLocation());
   bFootSmokeMoved=FootSmokeWalkDistance>10.f;
   bFootSmokeGrounded=Mouse->GetCharacterMovement()->IsMovingOnGround();
   if(auto* Friend=WalkingCompanion.Get()) {
    FootSmokeCompanionTravel=FVector::Dist(FootSmokeCompanionStart,Friend->GetActorLocation());
    bFootSmokeCompanionMoved=FootSmokeCompanionTravel>10.f;
    bFootSmokeCompanionGrounded=Friend->GetCharacterMovement()->IsMovingOnGround();
    bFootSmokeCompanionNearCar=FVector::Dist(Friend->GetActorLocation(),GetActorLocation())<320.f;
   }
   CompleteOnFootReturn(Mouse);
   bFootSmokeReentered=PC&&PC->GetPawn()==this;
  }
 }
 const bool Timeout=FootSmokeTime>=24.f;
 if(bFootSmokeReentered||Timeout) {
  bFootSmokeReported=true;
  auto Result=MakeShared<FJsonObject>();
  const bool Headless=FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
  Result->SetStringField(TEXT("scope"),Headless?TEXT("Native NullRHI on-foot transfer, movement and reentry; no rendering evidence"):TEXT("Native rendered on-foot transfer, movement and reentry; not a full game or 4K benchmark"));
  Result->SetBoolField(TEXT("nullrhi"),Headless);
  Result->SetBoolField(TEXT("screenshot_requested"),bFootSmokeScreenshotRequested);
  Result->SetBoolField(TEXT("companion_review_screenshot_requested"),bFootSmokeReviewShotRequested);
  Result->SetBoolField(TEXT("diagnostic_view_restored"),Headless||bFootSmokeViewRestored);
  Result->SetStringField(TEXT("rhi"),GDynamicRHI?GDynamicRHI->GetName():TEXT("unavailable"));
  if(GetWorld()->GetGameViewport()&&GetWorld()->GetGameViewport()->Viewport) {
   const FIntPoint Size=GetWorld()->GetGameViewport()->Viewport->GetSizeXY();
   Result->SetNumberField(TEXT("viewport_width"),Size.X);
   Result->SetNumberField(TEXT("viewport_height"),Size.Y);
  }
  Result->SetBoolField(TEXT("entered"),bFootSmokeExited);
  Result->SetBoolField(TEXT("moved_more_than_10_cm"),bFootSmokeMoved);
  Result->SetBoolField(TEXT("reentered"),bFootSmokeReentered);
  Result->SetBoolField(TEXT("walking_on_ground"),bFootSmokeGrounded);
  Result->SetBoolField(TEXT("companion_spawned"),bFootSmokeCompanionSpawned);
  Result->SetBoolField(TEXT("companion_followed_more_than_10_cm"),bFootSmokeCompanionMoved);
  Result->SetBoolField(TEXT("companion_walking_on_ground"),bFootSmokeCompanionGrounded);
  Result->SetBoolField(TEXT("companion_near_parked_car"),bFootSmokeCompanionNearCar);
  Result->SetNumberField(TEXT("companion_travel_cm"),FootSmokeCompanionTravel);
  Result->SetNumberField(TEXT("mouse_travel_cm"),FootSmokeWalkDistance);
  Result->SetNumberField(TEXT("parked_vehicle_displacement_cm"),bFootSmokeExited?FVector::Dist(FootSmokeVehicleStart,GetActorLocation()):-1.0);
  Result->SetBoolField(TEXT("passed"),bFootSmokeExited&&bFootSmokeMoved&&bFootSmokeGrounded&&
      bFootSmokeCompanionSpawned&&bFootSmokeCompanionMoved&&bFootSmokeCompanionGrounded&&
      bFootSmokeCompanionNearCar&&bFootSmokeReentered&&
      FVector::Dist(FootSmokeVehicleStart,GetActorLocation())<50.0);
  Result->SetNumberField(TEXT("mouse_egress_distance_cm"),FootSmokeStartDistance);
  Result->SetNumberField(TEXT("elapsed_s"),FootSmokeTime);
  FString Folder=FPaths::ProjectSavedDir();
  FParse::Value(FCommandLine::Get(),TEXT("LabOutput="),Folder);
  IFileManager::Get().MakeDirectory(*Folder,true);
  FString Json;FJsonSerializer::Serialize(Result,TJsonWriterFactory<>::Create(&Json));
  FFileHelper::SaveStringToFile(Json,*(Folder/TEXT("on_foot_smoke.json")));
  UE_LOG(LogTemp,Display,TEXT("SOFFUMBERGO_ON_FOOT_SMOKE %s"),*Json);
  if(PC)PC->ConsoleCommand(TEXT("quit"));
 }
}
