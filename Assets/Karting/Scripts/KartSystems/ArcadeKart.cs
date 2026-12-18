using System;
using UnityEngine;
using System.Collections.Generic;
using UnityEngine.VFX;

namespace KartGame.KartSystems
{
    public class ArcadeKart : MonoBehaviour
    {
        [System.Serializable]
        public class StatPowerup
        {
            public ArcadeKart.Stats modifiers;
            public string PowerUpID;
            public float ElapsedTime;
            public float MaxTime;
        }

        [System.Serializable]
        public struct Stats
        {
            [Header("Movement Settings")]
            [Min(0.001f), Tooltip("Top speed attainable when moving forward.")]
            public float TopSpeed;

            [Tooltip("How quickly the kart reaches top speed.")]
            public float Acceleration;

            [Min(0.001f), Tooltip("Top speed attainable when moving backward.")]
            public float ReverseSpeed;

            [Tooltip("How quickly the kart reaches top speed, when moving backward.")]
            public float ReverseAcceleration;

            [Tooltip("How quickly the kart starts accelerating from 0. A higher number means it accelerates faster sooner.")]
            [Range(0.2f, 1)]
            public float AccelerationCurve;

            [Tooltip("How quickly the kart slows down when the brake is applied.")]
            public float Braking;

            [Tooltip("How quickly the kart will reach a full stop when no inputs are made.")]
            public float CoastingDrag;

            [Range(0.0f, 1.0f)]
            [Tooltip("The amount of side-to-side friction.")]
            public float Grip;

            [Tooltip("How tightly the kart can turn left or right.")]
            public float Steer;

            [Tooltip("Additional gravity for when the kart is in the air.")]
            public float AddedGravity;

            // allow for stat adding for powerups.
            public static Stats operator +(Stats a, Stats b)
            {
                return new Stats
                {
                    Acceleration        = a.Acceleration + b.Acceleration,
                    AccelerationCurve   = a.AccelerationCurve + b.AccelerationCurve,
                    Braking             = a.Braking + b.Braking,
                    CoastingDrag        = a.CoastingDrag + b.CoastingDrag,
                    AddedGravity        = a.AddedGravity + b.AddedGravity,
                    Grip                = a.Grip + b.Grip,
                    ReverseAcceleration = a.ReverseAcceleration + b.ReverseAcceleration,
                    ReverseSpeed        = a.ReverseSpeed + b.ReverseSpeed,
                    TopSpeed            = a.TopSpeed + b.TopSpeed,
                    Steer               = a.Steer + b.Steer,
                };
            }
        }

        public Rigidbody Rigidbody { get; private set; }
        public InputData Input     { get; private set; }
        public float AirPercent    { get; private set; }
        public float GroundPercent { get; private set; }

        public ArcadeKart.Stats baseStats = new ArcadeKart.Stats
        {
            TopSpeed            = 10f,
            Acceleration        = 5f,
            AccelerationCurve   = 4f,
            Braking             = 10f,
            ReverseAcceleration = 5f,
            ReverseSpeed        = 5f,
            Steer               = 5f,
            CoastingDrag        = 4f,
            Grip                = .95f,
            AddedGravity        = 1f,
        };

        [Header("Vehicle Visual")] 
        public List<GameObject> m_VisualWheels;

        [Header("Vehicle Physics")]
        [Tooltip("The transform that determines the position of the kart's mass.")]
        public Transform CenterOfMass;

        [Range(0.0f, 20.0f), Tooltip("Coefficient used to reorient the kart in the air. The higher the number, the faster the kart will readjust itself along the horizontal plane.")]
        public float AirborneReorientationCoefficient = 3.0f;

        [Header("Drifting")]
        [Range(0.01f, 1.0f), Tooltip("The grip value when drifting.")]
        public float DriftGrip = 0.4f;
        [Range(0.0f, 10.0f), Tooltip("Additional steer when the kart is drifting.")]
        public float DriftAdditionalSteer = 5.0f;
        [Range(1.0f, 30.0f), Tooltip("The higher the angle, the easier it is to regain full grip.")]
        public float MinAngleToFinishDrift = 10.0f;
        [Range(0.01f, 0.99f), Tooltip("Mininum speed percentage to switch back to full grip.")]
        public float MinSpeedPercentToFinishDrift = 0.5f;
        [Range(1.0f, 20.0f), Tooltip("The higher the value, the easier it is to control the drift steering.")]
        public float DriftControl = 10.0f;
        [Range(0.0f, 20.0f), Tooltip("The lower the value, the longer the drift will last without trying to control it by steering.")]
        public float DriftDampening = 10.0f;

        [Header("VFX")]
        [Tooltip("VFX that will be placed on the wheels when drifting.")]
        public ParticleSystem DriftSparkVFX;
        [Range(0.0f, 0.2f), Tooltip("Offset to displace the VFX to the side.")]
        public float DriftSparkHorizontalOffset = 0.1f;
        [Range(0.0f, 90.0f), Tooltip("Angle to rotate the VFX.")]
        public float DriftSparkRotation = 17.0f;
        [Tooltip("VFX that will be placed on the wheels when drifting.")]
        public GameObject DriftTrailPrefab;
        [Range(-0.1f, 0.1f), Tooltip("Vertical to move the trails up or down and ensure they are above the ground.")]
        public float DriftTrailVerticalOffset;
        [Tooltip("VFX that will spawn upon landing, after a jump.")]
        public GameObject JumpVFX;
        [Tooltip("VFX that is spawn on the nozzles of the kart.")]
        public GameObject NozzleVFX;
        [Tooltip("List of the kart's nozzles.")]
        public List<Transform> Nozzles;

        [Header("Suspensions")]
        [Tooltip("The maximum extension possible between the kart's body and the wheels.")]
        [Range(0.0f, 1.0f)]
        public float SuspensionHeight = 0.2f;
        [Range(10.0f, 100000.0f), Tooltip("The higher the value, the stiffer the suspension will be.")]
        public float SuspensionSpring = 20000.0f;
        [Range(0.0f, 5000.0f), Tooltip("The higher the value, the faster the kart will stabilize itself.")]
        public float SuspensionDamp = 500.0f;
        [Tooltip("Vertical offset to adjust the position of the wheels relative to the kart's body.")]
        [Range(-1.0f, 1.0f)]
        public float WheelsPositionVerticalOffset = 0.0f;

        [Header("Physical Wheels")]
        [Tooltip("The physical representations of the Kart's wheels.")]
        public WheelCollider FrontLeftWheel;
        public WheelCollider FrontRightWheel;
        public WheelCollider RearLeftWheel;
        public WheelCollider RearRightWheel;

        [Tooltip("Which layers the wheels will detect.")]
        public LayerMask GroundLayers = Physics.DefaultRaycastLayers;

        // the input sources that can control the kart
        IInput[] m_Inputs;

        const float k_NullInput = 0.01f;
        const float k_NullSpeed = 0.01f;
        Vector3 m_VerticalReference = Vector3.up;

        // Drift params
        public bool WantsToDrift { get; private set; } = false;
        // ITM Kart: drift só com um botão próprio (DriftButton), e viragem suavizada no teclado
        [System.NonSerialized] public bool DriftSoBotao = false;
        [System.NonSerialized] public bool DriftButton = false;
        [System.NonSerialized] public bool SuavizarViragem = false;
        float m_ViragemSuave = 0f;
        public bool IsDrifting { get; private set; } = false;
        float m_CurrentGrip = 1.0f;
        float m_DriftTurningPower = 0.0f;
        float m_PreviousGroundPercent = 1.0f;
        readonly List<(GameObject trailRoot, WheelCollider wheel, TrailRenderer trail)> m_DriftTrailInstances = new List<(GameObject, WheelCollider, TrailRenderer)>();
        readonly List<(WheelCollider wheel, float horizontalOffset, float rotation, ParticleSystem sparks)> m_DriftSparkInstances = new List<(WheelCollider, float, float, ParticleSystem)>();

        // can the kart move?
        bool m_CanMove = true;
        float m_TempoNoAr, m_UltimoPo = -10f;
        List<StatPowerup> m_ActivePowerupList = new List<StatPowerup>();
        ArcadeKart.Stats m_FinalStats;

        Quaternion m_LastValidRotation;
        Vector3 m_LastValidPosition;
        Vector3 m_LastCollisionNormal;
        bool m_HasCollision;
        bool m_InAir = false;

        public void AddPowerup(StatPowerup statPowerup) => m_ActivePowerupList.Add(statPowerup);
        public void SetCanMove(bool move) => m_CanMove = move;
        public float GetMaxSpeed() => Mathf.Max(m_FinalStats.TopSpeed, m_FinalStats.ReverseSpeed);

        private void ActivateDriftVFX(bool active)
        {
            foreach (var vfx in m_DriftSparkInstances)
            {
                if (active && vfx.wheel.GetGroundHit(out WheelHit hit))
                {
                    if (!vfx.sparks.isPlaying)
                        vfx.sparks.Play();
                }
                else
                {
                    if (vfx.sparks.isPlaying)
                        vfx.sparks.Stop(true, ParticleSystemStopBehavior.StopEmitting);
                }
                    
            }

            foreach (var trail in m_DriftTrailInstances)
                trail.Item3.emitting = active && trail.wheel.GetGroundHit(out WheelHit hit);
        }

        private void UpdateDriftVFXOrientation()
        {
            foreach (var vfx in m_DriftSparkInstances)
            {
                vfx.sparks.transform.position = vfx.wheel.transform.position - (vfx.wheel.radius * Vector3.up) + (DriftTrailVerticalOffset * Vector3.up) + (transform.right * vfx.horizontalOffset);
                vfx.sparks.transform.rotation = transform.rotation * Quaternion.Euler(0.0f, 0.0f, vfx.rotation);
            }

            foreach (var trail in m_DriftTrailInstances)
            {
                trail.trailRoot.transform.position = trail.wheel.transform.position - (trail.wheel.radius * Vector3.up) + (DriftTrailVerticalOffset * Vector3.up);
                trail.trailRoot.transform.rotation = transform.rotation;
            }
        }

        void UpdateSuspensionParams(WheelCollider wheel)
        {
            wheel.suspensionDistance = SuspensionHeight;
            wheel.center = new Vector3(0.0f, WheelsPositionVerticalOffset, 0.0f);
            JointSpring spring = wheel.suspensionSpring;
            spring.spring = SuspensionSpring;
            spring.damper = SuspensionDamp;
            wheel.suspensionSpring = spring;
        }

        void Awake()
        {
            Rigidbody = GetComponent<Rigidbody>();
            m_Inputs = GetComponents<IInput>();

            UpdateSuspensionParams(FrontLeftWheel);
            UpdateSuspensionParams(FrontRightWheel);
            UpdateSuspensionParams(RearLeftWheel);
            UpdateSuspensionParams(RearRightWheel);

            m_CurrentGrip = baseStats.Grip;

            if (DriftSparkVFX != null)
            {
                AddSparkToWheel(RearLeftWheel, -DriftSparkHorizontalOffset, -DriftSparkRotation);
                AddSparkToWheel(RearRightWheel, DriftSparkHorizontalOffset, DriftSparkRotation);
            }

            if (DriftTrailPrefab != null)
            {
                AddTrailToWheel(RearLeftWheel);
                AddTrailToWheel(RearRightWheel);
            }

            if (NozzleVFX != null)
            {
                foreach (var nozzle in Nozzles)
                {
                    Instantiate(NozzleVFX, nozzle, false);
                }
            }
        }

        void AddTrailToWheel(WheelCollider wheel)
        {
            GameObject trailRoot = Instantiate(DriftTrailPrefab, gameObject.transform, false);
            TrailRenderer trail = trailRoot.GetComponentInChildren<TrailRenderer>();
            trail.emitting = false;
            m_DriftTrailInstances.Add((trailRoot, wheel, trail));
        }

        void AddSparkToWheel(WheelCollider wheel, float horizontalOffset, float rotation)
        {
            GameObject vfx = Instantiate(DriftSparkVFX.gameObject, wheel.transform, false);
            ParticleSystem spark = vfx.GetComponent<ParticleSystem>();
            spark.Stop();
            m_DriftSparkInstances.Add((wheel, horizontalOffset, -rotation, spark));
        }

        void FixedUpdate()
        {
            UpdateSuspensionParams(FrontLeftWheel);
            UpdateSuspensionParams(FrontRightWheel);
            UpdateSuspensionParams(RearLeftWheel);
            UpdateSuspensionParams(RearRightWheel);

            GatherInputs();

            // apply our powerups to create our finalStats
            TickPowerups();

            // apply our physics properties
            Rigidbody.centerOfMass = transform.InverseTransformPoint(CenterOfMass.position);

            int groundedCount = 0;
            if (FrontLeftWheel.isGrounded && FrontLeftWheel.GetGroundHit(out WheelHit hit))
                groundedCount++;
            if (FrontRightWheel.isGrounded && FrontRightWheel.GetGroundHit(out hit))
                groundedCount++;
            if (RearLeftWheel.isGrounded && RearLeftWheel.GetGroundHit(out hit))
                groundedCount++;
            if (RearRightWheel.isGrounded && RearRightWheel.GetGroundHit(out hit))
                groundedCount++;

            // calculate how grounded and airborne we are
            GroundPercent = (float) groundedCount / 4.0f;
            AirPercent = 1 - GroundPercent;

            // apply vehicle physics
            if (m_CanMove)
            {
                // ITM REMAKE: condução nova (MoverRemake); a antiga fica para comparar (ModeloRemake = false)
                if (ModeloRemake) MoverRemake(Input.Accelerate, Input.Brake, Input.TurnInput);
                else MoveVehicle(Input.Accelerate, Input.Brake, Input.TurnInput);
            }
            else { m_CargaSalto = 0f; }
            GroundAirbourne();

            m_PreviousGroundPercent = GroundPercent;

            UpdateDriftVFXOrientation();
        }

        void GatherInputs()
        {
            // reset input
            Input = new InputData();
            WantsToDrift = false;

            // gather nonzero input from our sources
            for (int i = 0; i < m_Inputs.Length; i++)
            {
                Input = m_Inputs[i].GenerateInput();
                bool paraFrente = Vector3.Dot(Rigidbody.linearVelocity, transform.forward) > 0.0f;
                WantsToDrift = DriftSoBotao ? (DriftButton && paraFrente && Mathf.Abs(Input.TurnInput) > 0.2f) : (Input.Brake && paraFrente);
            }

            // viragem progressiva: um toque vira pouco, segurar vira mais (volta depressa ao centro)
            if (SuavizarViragem)
            {
                var inp = Input;
                float alvo = inp.TurnInput;
                bool aVoltar = Mathf.Abs(alvo) < Mathf.Abs(m_ViragemSuave) || Mathf.Sign(alvo) != Mathf.Sign(m_ViragemSuave);
                m_ViragemSuave = Mathf.MoveTowards(m_ViragemSuave, alvo, Time.fixedDeltaTime * (aVoltar ? 7f : 2.6f));
                inp.TurnInput = m_ViragemSuave;
                Input = inp;
            }
        }

        void TickPowerups()
        {
            // remove all elapsed powerups
            m_ActivePowerupList.RemoveAll((p) => { return p.ElapsedTime > p.MaxTime; });

            // zero out powerups before we add them all up
            var powerups = new Stats();

            // add up all our powerups
            for (int i = 0; i < m_ActivePowerupList.Count; i++)
            {
                var p = m_ActivePowerupList[i];

                // add elapsed time
                p.ElapsedTime += Time.fixedDeltaTime;

                // add up the powerups
                powerups += p.modifiers;
            }

            // add powerups to our final stats
            m_FinalStats = baseStats + powerups;

            // clamp values in finalstats
            m_FinalStats.Grip = Mathf.Clamp(m_FinalStats.Grip, 0, 1);
        }

        void GroundAirbourne()
        {
            // while in the air, fall faster
            if (AirPercent >= 1)
            {
                Rigidbody.linearVelocity += Physics.gravity * Time.fixedDeltaTime * m_FinalStats.AddedGravity;
            }
        }

        public void Reset()
        {
            Vector3 euler = transform.rotation.eulerAngles;
            euler.x = euler.z = 0f;
            transform.rotation = Quaternion.Euler(euler);
        }

        public float LocalSpeed()
        {
            if (m_CanMove)
            {
                float dot = Vector3.Dot(transform.forward, Rigidbody.linearVelocity);
                if (Mathf.Abs(dot) > 0.1f)
                {
                    float speed = Rigidbody.linearVelocity.magnitude;
                    return dot < 0 ? -(speed / m_FinalStats.ReverseSpeed) : (speed / m_FinalStats.TopSpeed);
                }
                return 0f;
            }
            else
            {
                // use this value to play kart sound when it is waiting the race start countdown.
                return Input.Accelerate ? 1.0f : 0.0f;
            }
        }

        void OnCollisionEnter(Collision collision)
        {
            m_HasCollision = true;
            if (ModeloRemake && m_CanMove) Raspar(collision);
        }
        void OnCollisionExit(Collision collision) => m_HasCollision = false;

        void OnCollisionStay(Collision collision)
        {
            m_HasCollision = true;
            m_LastCollisionNormal = Vector3.zero;
            float dot = -1.0f;

            // ITM v0.6.5: GetContact em vez de "collision.contacts" (que criava um array novo em CADA passo de física
            // enquanto o kart roçava num muro ou no terreno = lixo para o GC = picos de lag nas curvas rápidas)
            int n = collision.contactCount;
            for (int i = 0; i < n; i++)
            {
                var contact = collision.GetContact(i);
                if (Vector3.Dot(contact.normal, Vector3.up) > dot)
                    m_LastCollisionNormal = contact.normal;
            }
        }

        void MoveVehicle(bool accelerate, bool brake, float turnInput)
        {
            float accelInput = (accelerate ? 1.0f : 0.0f) - (brake ? 1.0f : 0.0f);

            // manual acceleration curve coefficient scalar
            float accelerationCurveCoeff = 5;
            Vector3 localVel = transform.InverseTransformVector(Rigidbody.linearVelocity);

            bool accelDirectionIsFwd = accelInput >= 0;
            bool localVelDirectionIsFwd = localVel.z >= 0;

            // use the max speed for the direction we are going--forward or reverse.
            float maxSpeed = localVelDirectionIsFwd ? m_FinalStats.TopSpeed : m_FinalStats.ReverseSpeed;
            float accelPower = accelDirectionIsFwd ? m_FinalStats.Acceleration : m_FinalStats.ReverseAcceleration;

            float currentSpeed = Rigidbody.linearVelocity.magnitude;
            float accelRampT = currentSpeed / maxSpeed;
            float multipliedAccelerationCurve = m_FinalStats.AccelerationCurve * accelerationCurveCoeff;
            float accelRamp = Mathf.Lerp(multipliedAccelerationCurve, 1, accelRampT * accelRampT);

            bool isBraking = (localVelDirectionIsFwd && brake) || (!localVelDirectionIsFwd && accelerate);

            // if we are braking (moving reverse to where we are going)
            // use the braking accleration instead
            float finalAccelPower = isBraking ? m_FinalStats.Braking : accelPower;

            float finalAcceleration = finalAccelPower * accelRamp;

            // apply inputs to forward/backward
            float turningPower = IsDrifting ? m_DriftTurningPower : turnInput * m_FinalStats.Steer;

            Quaternion turnAngle = Quaternion.AngleAxis(turningPower, transform.up);
            Vector3 fwd = turnAngle * transform.forward;
            Vector3 movement = fwd * accelInput * finalAcceleration * ((m_HasCollision || GroundPercent > 0.0f) ? 1.0f : 0.0f);

            // forward movement
            bool wasOverMaxSpeed = currentSpeed >= maxSpeed;

            // if over max speed, cannot accelerate faster.
            if (wasOverMaxSpeed && !isBraking) 
                movement *= 0.0f;

            Vector3 newVelocity = Rigidbody.linearVelocity + movement * Time.fixedDeltaTime;
            newVelocity.y = Rigidbody.linearVelocity.y;

            //  clamp max speed if we are on ground
            if (GroundPercent > 0.0f && !wasOverMaxSpeed)
            {
                newVelocity = Vector3.ClampMagnitude(newVelocity, maxSpeed);
            }

            // coasting is when we aren't touching accelerate
            if (Mathf.Abs(accelInput) < k_NullInput && GroundPercent > 0.0f)
            {
                newVelocity = Vector3.MoveTowards(newVelocity, new Vector3(0, Rigidbody.linearVelocity.y, 0), Time.fixedDeltaTime * m_FinalStats.CoastingDrag);
            }

            Rigidbody.linearVelocity = newVelocity;

            // Drift
            if (GroundPercent > 0.0f)
            {
                if (m_InAir)
                {
                    m_InAir = false;
                    // ITM v0.6.5: o pó de aterrar era criado (Instantiate) SEMPRE que as 4 rodas largavam o chão nem que fosse
                    // 1 passo de física — nas lombas, nas curvas rápidas e nos mapas com terreno (Natal, Submerso) eram
                    // dezenas por segundo com 5 karts = picos de lag. Agora só depois de um salto a sério (0,35 s no ar).
                    if (JumpVFX != null && m_TempoNoAr > 0.35f && Time.time - m_UltimoPo > 0.5f)
                    {
                        m_UltimoPo = Time.time;
                        Instantiate(JumpVFX, transform.position, Quaternion.identity);
                    }
                }
                m_TempoNoAr = 0f;

                // manual angular velocity coefficient
                float angularVelocitySteering = 0.4f;
                float angularVelocitySmoothSpeed = 20f;

                // turning is reversed if we're going in reverse and pressing reverse
                if (!localVelDirectionIsFwd && !accelDirectionIsFwd) 
                    angularVelocitySteering *= -1.0f;

                var angularVel = Rigidbody.angularVelocity;

                // move the Y angular velocity towards our target
                angularVel.y = Mathf.MoveTowards(angularVel.y, turningPower * angularVelocitySteering, Time.fixedDeltaTime * angularVelocitySmoothSpeed);

                // apply the angular velocity
                Rigidbody.angularVelocity = angularVel;

                // rotate rigidbody's velocity as well to generate immediate velocity redirection
                // manual velocity steering coefficient
                float velocitySteering = 25f;

                // If the karts lands with a forward not in the velocity direction, we start the drift
                if (GroundPercent >= 0.0f && m_PreviousGroundPercent < 0.1f)
                {
                    Vector3 flattenVelocity = Vector3.ProjectOnPlane(Rigidbody.linearVelocity, m_VerticalReference).normalized;
                    if (Vector3.Dot(flattenVelocity, transform.forward * Mathf.Sign(accelInput)) < Mathf.Cos(MinAngleToFinishDrift * Mathf.Deg2Rad))
                    {
                        IsDrifting = true;
                        m_CurrentGrip = DriftGrip;
                        m_DriftTurningPower = 0.0f;
                    }
                }

                // Drift Management
                if (!IsDrifting)
                {
                    if ((WantsToDrift || (!DriftSoBotao && isBraking)) && currentSpeed > maxSpeed * MinSpeedPercentToFinishDrift)
                    {
                        IsDrifting = true;
                        m_DriftTurningPower = turningPower + (Mathf.Sign(turningPower) * DriftAdditionalSteer);
                        m_CurrentGrip = DriftGrip;

                        ActivateDriftVFX(true);
                    }
                }

                if (IsDrifting)
                {
                    float turnInputAbs = Mathf.Abs(turnInput);
                    if (turnInputAbs < k_NullInput)
                        m_DriftTurningPower = Mathf.MoveTowards(m_DriftTurningPower, 0.0f, Mathf.Clamp01(DriftDampening * Time.fixedDeltaTime));

                    // Update the turning power based on input
                    float driftMaxSteerValue = m_FinalStats.Steer + DriftAdditionalSteer;
                    m_DriftTurningPower = Mathf.Clamp(m_DriftTurningPower + (turnInput * Mathf.Clamp01(DriftControl * Time.fixedDeltaTime)), -driftMaxSteerValue, driftMaxSteerValue);

                    bool facingVelocity = Vector3.Dot(Rigidbody.linearVelocity.normalized, transform.forward * Mathf.Sign(accelInput)) > Mathf.Cos(MinAngleToFinishDrift * Mathf.Deg2Rad);

                    bool canEndDrift = true;
                    if (DriftSoBotao)
                        canEndDrift = !DriftButton;   // larga o botão = acaba o drift
                    else if (isBraking)
                        canEndDrift = false;
                    else if (!facingVelocity)
                        canEndDrift = false;
                    else if (turnInputAbs >= k_NullInput && currentSpeed > maxSpeed * MinSpeedPercentToFinishDrift)
                        canEndDrift = false;

                    if (canEndDrift || currentSpeed < k_NullSpeed)
                    {
                        // No Input, and car aligned with speed direction => Stop the drift
                        IsDrifting = false;
                        m_CurrentGrip = m_FinalStats.Grip;
                    }

                }

                // rotate our velocity based on current steer value
                Rigidbody.linearVelocity = Quaternion.AngleAxis(turningPower * Mathf.Sign(localVel.z) * velocitySteering * m_CurrentGrip * Time.fixedDeltaTime, transform.up) * Rigidbody.linearVelocity;
            }
            else
            {
                m_InAir = true;
                m_TempoNoAr += Time.fixedDeltaTime;
            }

            bool validPosition = false;
            if (Physics.Raycast(transform.position + (transform.up * 0.1f), -transform.up, out RaycastHit hit, 3.0f, 1 << 9 | 1 << 10 | 1 << 11)) // Layer: ground (9) / Environment(10) / Track (11)
            {
                Vector3 lerpVector = (m_HasCollision && m_LastCollisionNormal.y > hit.normal.y) ? m_LastCollisionNormal : hit.normal;
                m_VerticalReference = Vector3.Slerp(m_VerticalReference, lerpVector, Mathf.Clamp01(AirborneReorientationCoefficient * Time.fixedDeltaTime * (GroundPercent > 0.0f ? 10.0f : 1.0f)));    // Blend faster if on ground
            }
            else
            {
                Vector3 lerpVector = (m_HasCollision && m_LastCollisionNormal.y > 0.0f) ? m_LastCollisionNormal : Vector3.up;
                m_VerticalReference = Vector3.Slerp(m_VerticalReference, lerpVector, Mathf.Clamp01(AirborneReorientationCoefficient * Time.fixedDeltaTime));
            }

            validPosition = GroundPercent > 0.7f && !m_HasCollision && Vector3.Dot(m_VerticalReference, Vector3.up) > 0.9f;

            // Airborne / Half on ground management
            if (GroundPercent < 0.7f)
            {
                Rigidbody.angularVelocity = new Vector3(0.0f, Rigidbody.angularVelocity.y * 0.98f, 0.0f);
                Vector3 finalOrientationDirection = Vector3.ProjectOnPlane(transform.forward, m_VerticalReference);
                finalOrientationDirection.Normalize();
                if (finalOrientationDirection.sqrMagnitude > 0.0f)
                {
                    Rigidbody.MoveRotation(Quaternion.Lerp(Rigidbody.rotation, Quaternion.LookRotation(finalOrientationDirection, m_VerticalReference), Mathf.Clamp01(AirborneReorientationCoefficient * Time.fixedDeltaTime)));
                }
            }
            else if (validPosition)
            {
                m_LastValidPosition = transform.position;
                m_LastValidRotation.eulerAngles = new Vector3(0.0f, transform.rotation.y, 0.0f);
            }

            ActivateDriftVFX(IsDrifting && GroundPercent > 0.0f);
        }
    
        // =====================================================================================================================
        // ITM REMAKE (18/12/2026): CONDUÇÃO NOVA. Pesquisa: Mario Kart World (salto carregado, deslizar pelas paredes) e os
        // controladores "arcade" que mandam diretamente na velocidade em vez de simular pneus (Unity "Building an arcade
        // racer", MadKart, Mix and Jam). A velocidade divide-se em FRENTE, LADO e CIMA (no plano da estrada):
        //  - FRENTE: acelera pela curva do kart, trava forte, perde 1/4 da gravidade nas subidas e ganha nas descidas;
        //  - LADO: some-se pela aderência (14 x Grip por segundo); a derrapar quase não some (2,8) e o kart desliza de verdade;
        //  - VIRAR: rapidez de rotação própria (graus/s), mais viva a meio gás e mais calma a fundo (estável a 140 km/h);
        //  - DRIFT: saltinho de 3 m/s ao começar, sentido fixo; virar para dentro aperta, para fora alarga (62–100 %);
        //  - SALTO CARREGADO: segurar o drift a direito carrega (0,3 s a 1 s); ao largar salta (5,5 a 8,5 m/s) e ao aterrar
        //    ganha um turbo; virar enquanto carrega passa a drift;
        //  - PAREDES: bater de raspão (menos de 60°) desliza pela parede e guarda 94 % da velocidade; de frente ressalta (35 %);
        //  - NO AR: 35 % da viragem e o salto carregado conta como truque.
        // =====================================================================================================================
        public static bool ModeloRemake = true;
        float m_CargaSalto, m_DriftDir, m_TempoAr;
        bool m_SaltoCarregado;
        public float CargaSalto => Mathf.Clamp01((m_CargaSalto - 0.3f) / 0.7f);   // 0..1 (para as faíscas do salto)
        public int SaltosCarregados { get; private set; }
        // REMAKE: traços dos karts LENDA (ITMLendaRK) — 0,94 = paredes normais; 0,35 = no ar normal; 1 = drift normal
        public float GuardaParede = 0.94f, ControloAr = 0.35f, SaltoExtra = 0f, DriftExtra = 1f;                         // conta os saltos que aterraram (para o ITMConducao)

        static float CurvaViragem(float s)
        {
            s = Mathf.Abs(s);
            if (s < 0.12f) return Mathf.Lerp(0.25f, 0.85f, s / 0.12f);
            if (s < 0.4f) return Mathf.Lerp(0.85f, 1f, (s - 0.12f) / 0.28f);
            return Mathf.Lerp(1f, 0.74f, (s - 0.4f) / 0.6f);
        }

        void MoverRemake(bool accelerate, bool brake, float turnInput)
        {
            float dt = Time.fixedDeltaTime;
            bool noChao = GroundPercent > 0f || m_HasCollision && m_LastCollisionNormal.y > 0.6f;
            Vector3 up = noChao ? m_VerticalReference : Vector3.up;
            Vector3 fwd = Vector3.ProjectOnPlane(transform.forward, up).normalized;
            if (fwd.sqrMagnitude < 0.01f) fwd = transform.forward;
            Vector3 right = Vector3.Cross(up, fwd);
            Vector3 v = Rigidbody.linearVelocity;
            float vf = Vector3.Dot(v, fwd), vl = Vector3.Dot(v, right), vu = Vector3.Dot(v, up);
            float top = Mathf.Max(1f, m_FinalStats.TopSpeed), s = vf / top;
            float accelInput = (accelerate ? 1f : 0f) - (brake ? 1f : 0f);

            if (noChao)
            {
                if (m_InAir)
                {
                    m_InAir = false;
                    if (JumpVFX != null && m_TempoNoAr > 0.35f && Time.time - m_UltimoPo > 0.5f) { m_UltimoPo = Time.time; Instantiate(JumpVFX, transform.position, Quaternion.identity); }
                    if (m_SaltoCarregado)   // aterrou de um salto carregado: turbo
                    {
                        m_SaltoCarregado = false; SaltosCarregados++;
                        AddPowerup(new StatPowerup { PowerUpID = "salto_carregado", MaxTime = 0.7f, modifiers = new Stats { TopSpeed = 3.5f, Acceleration = 25f } });
                        vf += 3f;
                    }
                }
                m_TempoNoAr = 0f;

                // ---- FRENTE
                if (accelInput > 0f)
                {
                    if (vf < top) vf += m_FinalStats.Acceleration * Mathf.Lerp(m_FinalStats.AccelerationCurve * 5f, 1f, Mathf.Clamp01(s * s)) * dt;
                    else vf = Mathf.MoveTowards(vf, top, 6f * dt);   // acabou o turbo: volta devagar à velocidade normal
                    if (vf < -0.5f) vf += m_FinalStats.Braking * dt;   // ia de marcha-atrás
                }
                else if (accelInput < 0f)
                {
                    if (vf > 0.5f) vf -= m_FinalStats.Braking * dt;
                    else vf = Mathf.Max(-m_FinalStats.ReverseSpeed, vf - m_FinalStats.ReverseAcceleration * dt);
                }
                else vf = Mathf.MoveTowards(vf, 0f, m_FinalStats.CoastingDrag * dt);
                vf += Vector3.Dot(Physics.gravity, fwd) * 0.75f * dt;   // descidas dão velocidade, subidas tiram

                // ---- SALTO CARREGADO e DRIFT (botão de drift do ITM)
                bool botao = DriftSoBotao ? DriftButton : brake;
                if (!IsDrifting)
                {
                    if (botao && vf > top * 0.25f && Mathf.Abs(turnInput) < 0.3f && m_CargaSalto >= 0f) m_CargaSalto += dt;
                    bool querDrift = WantsToDrift && vf > top * MinSpeedPercentToFinishDrift && Mathf.Abs(turnInput) > 0.35f;
                    if (querDrift)
                    {
                        IsDrifting = true; m_DriftDir = Mathf.Sign(turnInput); m_CurrentGrip = DriftGrip;
                        m_DriftTurningPower = turnInput * m_FinalStats.Steer;
                        if (m_CargaSalto < 0.3f) vu = Mathf.Max(vu, 3f);   // saltinho do início do drift
                        m_CargaSalto = 0f;
                        ActivateDriftVFX(true);
                    }
                    else if (!botao && m_CargaSalto > 0f)
                    {
                        if (m_CargaSalto >= 0.3f) { vu = 5.5f + 3f * CargaSalto + SaltoExtra; vf += 1.5f; m_SaltoCarregado = true; }
                        m_CargaSalto = 0f;
                    }
                }
                else
                {
                    m_CargaSalto = 0f;
                    bool acaba = DriftSoBotao ? !DriftButton : !brake;
                    if (acaba || vf < top * 0.2f) { IsDrifting = false; m_CurrentGrip = m_FinalStats.Grip; }
                }

                // ---- VIRAR
                float yawMax = m_FinalStats.Steer * 28f * CurvaViragem(s);
                float yaw;
                if (IsDrifting) yaw = m_DriftDir * yawMax * 1.15f * DriftExtra * Mathf.Lerp(0.62f, 1f, Mathf.Clamp01(0.5f + 0.5f * turnInput * m_DriftDir));
                else yaw = turnInput * yawMax * (vf < -0.5f ? -1f : 1f) * Mathf.Clamp01(Mathf.Abs(vf) / 2f);

                // ---- LADO (aderência)
                float k = IsDrifting ? 2.8f : 14f * Mathf.Clamp(m_FinalStats.Grip, 0.2f, 1.2f);
                vl *= Mathf.Exp(-k * dt);
                if (IsDrifting) vl -= m_DriftDir * Mathf.Abs(vf) * 0.5f * dt;   // o kart "escorrega" para fora da curva

                var avAtual = Rigidbody.angularVelocity;
                Vector3 inclinar = (avAtual - up * Vector3.Dot(avAtual, up)) * Mathf.Exp(-6f * dt);   // a suspensão continua a inclinar o kart
                Rigidbody.angularVelocity = inclinar + up * (yaw * Mathf.Deg2Rad);
                v = fwd * vf + right * vl + up * vu;
                if (vf > top * 1.6f) v = Vector3.ClampMagnitude(v, top * 1.6f);
                Rigidbody.linearVelocity = v;
            }
            else
            {
                m_InAir = true; m_TempoNoAr += dt;
                if (m_TempoNoAr > 0.6f && IsDrifting) { IsDrifting = false; m_CurrentGrip = m_FinalStats.Grip; }
                // no ar: 35 % da viragem, sem acelerar
                float yawMax = m_FinalStats.Steer * 24f * ControloAr;
                var av = Rigidbody.angularVelocity; av.y = Mathf.MoveTowards(av.y, turnInput * yawMax * Mathf.Deg2Rad, dt * 6f);
                Rigidbody.angularVelocity = new Vector3(0f, av.y, 0f);
            }

            // ---- orientação no ar e referência do chão (igual ao modelo antigo)
            if (Physics.Raycast(transform.position + (transform.up * 0.1f), -transform.up, out RaycastHit hit, 3.0f, 1 << 9 | 1 << 10 | 1 << 11))
            {
                Vector3 lerpVector = (m_HasCollision && m_LastCollisionNormal.y > hit.normal.y) ? m_LastCollisionNormal : hit.normal;
                m_VerticalReference = Vector3.Slerp(m_VerticalReference, lerpVector, Mathf.Clamp01(AirborneReorientationCoefficient * dt * (GroundPercent > 0.0f ? 10.0f : 1.0f)));
            }
            else
            {
                Vector3 lerpVector = (m_HasCollision && m_LastCollisionNormal.y > 0.0f) ? m_LastCollisionNormal : Vector3.up;
                m_VerticalReference = Vector3.Slerp(m_VerticalReference, lerpVector, Mathf.Clamp01(AirborneReorientationCoefficient * dt));
            }
            if (GroundPercent < 0.7f)
            {
                Vector3 dirF = Vector3.ProjectOnPlane(transform.forward, m_VerticalReference).normalized;
                if (dirF.sqrMagnitude > 0.0f)
                    Rigidbody.MoveRotation(Quaternion.Lerp(Rigidbody.rotation, Quaternion.LookRotation(dirF, m_VerticalReference), Mathf.Clamp01(AirborneReorientationCoefficient * dt)));
            }
            else if (GroundPercent > 0.7f && !m_HasCollision && Vector3.Dot(m_VerticalReference, Vector3.up) > 0.9f)
            {
                m_LastValidPosition = transform.position;
                m_LastValidRotation.eulerAngles = new Vector3(0.0f, transform.rotation.y, 0.0f);
            }
            ActivateDriftVFX(IsDrifting && GroundPercent > 0.0f);
        }

        // PAREDES: de raspão desliza (guarda 94 %), de frente ressalta (35 %). Os choques entre karts ficam com o ITMConducao.
        void Raspar(Collision c)
        {
            if (c.rigidbody != null && c.rigidbody.GetComponent<ArcadeKart>() != null) return;
            if (c.contactCount == 0) return;
            Vector3 n = c.GetContact(0).normal;
            if (Mathf.Abs(n.y) > 0.5f) return;   // chão / rampa, não é parede
            n.y = 0f; n.Normalize();
            Vector3 v = Rigidbody.linearVelocity; Vector3 vh = new Vector3(v.x, 0f, v.z);
            float vel = vh.magnitude; if (vel < 4f) return;
            float frontal = Vector3.Dot(vh / vel, -n);   // 1 = de frente
            Vector3 nova;
            if (frontal < 0.5f) nova = Vector3.ProjectOnPlane(vh, n) * GuardaParede + n * 1.5f;   // de raspão (< 60°)
            else nova = Vector3.Reflect(vh, n) * (GuardaParede >= 0.999f ? 0.6f : 0.35f);
            Rigidbody.linearVelocity = new Vector3(nova.x, v.y, nova.z);
            if (IsDrifting && frontal >= 0.5f) { IsDrifting = false; m_CurrentGrip = m_FinalStats.Grip; }
        }
}
}
