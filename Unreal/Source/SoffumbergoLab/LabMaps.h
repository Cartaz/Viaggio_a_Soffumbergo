#pragma once
#include "CoreMinimal.h"
#include "Engine/World.h"

/** Maps built from the real LiDAR territory; any other map is the synthetic driving laboratory. */
inline bool SoffumbergoIsGeographicMap(const UWorld* World) {
 if(!World)return false;
 const FString Name=World->GetMapName();
 return Name.Contains(TEXT("ValleLiDAR"))||Name.Contains(TEXT("CircuitoSoffumbergo"))||Name.Contains(TEXT("CircuitoGuidabile"));
}

/** The streamed, drivable circuit with road meshes. */
inline bool SoffumbergoIsDrivingMap(const UWorld* World) {
 return World&&World->GetMapName().Contains(TEXT("CircuitoGuidabile"));
}
