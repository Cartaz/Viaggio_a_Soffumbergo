#pragma once
#include "CoreMinimal.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

/**
 * Shared by Bernie and Bianca. Uniform scale preserves the original anatomy,
 * including eye size. The real imported mesh bounds (GetBounds(), not the
 * asset pivot) are placed on the capsule feet.
 * Returns the applied scale, or 0 when the asset has degenerate bounds.
 */
inline float SoffumbergoFitMouseMesh(USkeletalMeshComponent* Mesh,const USkeletalMesh* Asset,
                                     double VisualHeightCm,float CapsuleHalfHeightCm,
                                     FBoxSphereBounds& OutBounds) {
 OutBounds=Asset->GetBounds();
 const double HalfHeight=OutBounds.BoxExtent.Z;
 if(HalfHeight<=0.1)return 0.f;
 const float Scale=FMath::Clamp(float(VisualHeightCm/(2.0*HalfHeight)),0.0001f,2.f);
 Mesh->SetRelativeScale3D(FVector(Scale));
 Mesh->SetRelativeLocation(FVector(-OutBounds.Origin.X*Scale,-OutBounds.Origin.Y*Scale,
                                   -CapsuleHalfHeightCm-(OutBounds.Origin.Z-HalfHeight)*Scale));
 return Scale;
}
