using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class BuildTrack3Scene
{
    private const string SrcScene = "Assets/Scenes/F1TENTH.unity";
    private const string DstScene = "Assets/Scenes/F1TENTH_Track3.unity";
    private const string FbxPath = "Assets/Track3_F1Tenth/Track3_F1Tenth.fbx";

    [MenuItem("AutoDRIVE/Reset Car Physics (Smooth & Planted)")]
    public static void ImproveCarGrip()
    {
        var car = GameObject.Find("F1TENTH");
        if (car == null)
        {
            Debug.LogWarning("Could not find F1TENTH in active scene.");
            return;
        }

        // 1. Restore safe, smooth WheelCollider friction (stock is 1.0 / 0.8; mild 1.15 / 0.90 avoids flipping or flying)
        var wheels = car.GetComponentsInChildren<WheelCollider>(true);
        foreach (var wc in wheels)
        {
            var sf = wc.sidewaysFriction;
            sf.extremumSlip = 0.2f;
            sf.extremumValue = 1.0f;
            sf.asymptoteSlip = 0.5f;
            sf.asymptoteValue = 0.75f;
            sf.stiffness = 1.15f;
            wc.sidewaysFriction = sf;

            var ff = wc.forwardFriction;
            ff.extremumSlip = 0.4f;
            ff.extremumValue = 1.0f;
            ff.asymptoteSlip = 0.8f;
            ff.asymptoteValue = 0.5f;
            ff.stiffness = 0.90f;
            wc.forwardFriction = ff;

            EditorUtility.SetDirty(wc);
        }

        // 2. Remove Rigidbody rotation constraints (freezing X/Z on a WheelCollider car causes PhysX vertical bounce/flying!)
        foreach (var rb in car.GetComponentsInChildren<Rigidbody>(true))
        {
            rb.constraints = RigidbodyConstraints.None;
            EditorUtility.SetDirty(rb);
        }

        // 3. Ensure Floor uses default PhysicMaterial
        var floor = GameObject.Find("Floor");
        if (floor != null)
        {
            var col = floor.GetComponent<Collider>();
            if (col != null)
            {
                col.sharedMaterial = null;
                EditorUtility.SetDirty(col);
            }
        }

        AssetDatabase.SaveAssets();
        SaveCurrentScene();
        Debug.Log("=== Reset Car Physics: constraints=None, WheelCollider sideways=1.15, forward=0.90 ===");
    }

    [MenuItem("AutoDRIVE/Fix Spawn (Chequered Flag), Close Gaps & Fix Trackcam")]
    public static void FixSpawnAndCloseGap()
    {
        Debug.Log("=== BuildTrack3Scene v6: FixSpawnAndCloseGap starting ===");

        // 1. Move F1TENTH onto the center of the chequered flag (Linea_Meta), facing RIGHT (+X) along the track
        var car = GameObject.Find("F1TENTH");
        var meta = GameObject.Find("Linea_Meta");
        if (car != null && meta != null)
        {
            var rend = meta.GetComponentInChildren<Renderer>();
            Vector3 center = rend != null ? rend.bounds.center : meta.transform.position;
            car.transform.position = new Vector3(center.x, 0.08f, center.z - 0.30f);
            car.transform.rotation = Quaternion.Euler(0f, 90f, 0f);
            Debug.Log("v6: Moved F1TENTH onto Linea_Meta at: " + car.transform.position + " rot=" + car.transform.eulerAngles);
        }
        else
        {
            Debug.LogWarning("Could not find F1TENTH or Linea_Meta in the active scene.");
        }

        // 2. Load exact yellow/orange barrier material from Assets/Track3_F1Tenth/Naranja_Tela.mat
        var barreras = GameObject.Find("Barreras_Collider");
        var trackRoot = GameObject.Find("Track3_F1Tenth");

        Material barrierMat = AssetDatabase.LoadAssetAtPath<Material>("Assets/Track3_F1Tenth/Naranja_Tela.mat");
        if (barrierMat == null)
        {
            barrierMat = AssetDatabase.LoadAssetAtPath<Material>("Assets/Track3_F1Tenth/Naranja_Tela 1.mat");
        }
        if (barrierMat == null && trackRoot != null)
        {
            foreach (var r in trackRoot.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (r.gameObject.name.Contains("Tubo") && r.sharedMaterial != null)
                {
                    barrierMat = r.sharedMaterial;
                    break;
                }
            }
        }

        int origLayer = barreras != null ? barreras.layer : 0;
        string origTag = barreras != null ? barreras.tag : "Untagged";
        PhysicMaterial origPhysMat = null;
        if (barreras != null)
        {
            var origCol = barreras.GetComponent<Collider>();
            if (origCol != null) origPhysMat = origCol.sharedMaterial;
        }

        // Remove any previous gap barriers
        foreach (var oldName in new[] {
            "MiddleGapBarrier", "MiddleGapBarrier_Left", "MiddleGapBarrier_Right",
            "MiddleGapBarrier_A1", "MiddleGapBarrier_A2", "MiddleGapBarrier_B",
            "MiddleGapCurve_Left", "MiddleGapCurve_Right" })
        {
            var oldObj = GameObject.Find(oldName);
            if (oldObj != null) Object.DestroyImmediate(oldObj);
        }

        if (barreras != null)
        {
            var mf = barreras.GetComponent<MeshFilter>();
            var mesh = mf != null ? mf.sharedMesh : null;
            float unitScale = (mesh != null && mesh.bounds.size.x > 100f) ? 100f : 1f;

            Vector3 FbxToWorld(float fx, float fz)
            {
                Vector3 localPt = new Vector3(-fx * unitScale, 0.22f * unitScale, fz * unitScale);
                Vector3 wp = barreras.transform.TransformPoint(localPt);
                wp.y = 0.22f;
                return wp;
            }

            // Right gap in Trackcam: flush centerline curve from bottom-right tube tip to top-right tube tip
            var rightCurve = CreateCurvedBarrier("MiddleGapCurve_Right",
                FbxToWorld(-5.25f, 0.05f),
                FbxToWorld(-5.22f, 0.85f),
                FbxToWorld(-4.85f, 1.48f),
                FbxToWorld(-4.35f, 1.66f),
                12, barrierMat, origLayer, origTag, origPhysMat, trackRoot);

            // Left gap in Trackcam: flush centerline curve from bottom-left tube tip to top-left tube tip
            var leftCurve = CreateCurvedBarrier("MiddleGapCurve_Left",
                FbxToWorld(5.02f, -0.58f),
                FbxToWorld(5.46f, 0.05f),
                FbxToWorld(5.36f, 1.18f),
                FbxToWorld(4.64f, 1.62f),
                14, barrierMat, origLayer, origTag, origPhysMat, trackRoot);

            Selection.objects = new Object[] { leftCurve, rightCurve };
            Debug.Log("v6: Created flush yellow curved barriers (mat=" + (barrierMat != null ? barrierMat.name : "null") + ", layer=" + origLayer + ").");

            // 3. Keep Trackcam framing full track
            FixTrackcam(barreras);
        }
        else
        {
            Debug.LogWarning("Could not find Barreras_Collider in active scene.");
        }

        SaveCurrentScene();
    }

    private static GameObject CreateCurvedBarrier(string parentName, Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3,
        int segments, Material mat, int layer, string tag, PhysicMaterial physMat, GameObject trackRoot)
    {
        var parent = new GameObject(parentName);
        parent.layer = layer;
        if (!string.IsNullOrEmpty(tag)) parent.tag = tag;
        if (trackRoot != null) parent.transform.SetParent(trackRoot.transform, true);

        Vector3 EvalBezier(float t)
        {
            float u = 1f - t;
            return u * u * u * p0 + 3f * u * u * t * p1 + 3f * u * t * t * p2 + t * t * t * p3;
        }

        for (int i = 0; i < segments; i++)
        {
            float t0 = (float)i / segments;
            float t1 = (float)(i + 1) / segments;
            Vector3 a = EvalBezier(t0);
            Vector3 b = EvalBezier(t1);
            Vector3 dir = b - a;
            float len = dir.magnitude + 0.03f; // flush seam, nothing sticks out

            var seg = GameObject.CreatePrimitive(PrimitiveType.Cube);
            seg.name = parentName + "_Seg" + i;
            seg.layer = layer;
            if (!string.IsNullOrEmpty(tag)) seg.tag = tag;
            seg.isStatic = true;
            seg.transform.SetParent(parent.transform, true);
            seg.transform.position = (a + b) * 0.5f;
            seg.transform.rotation = Quaternion.LookRotation(dir.normalized, Vector3.up);
            seg.transform.localScale = new Vector3(0.28f, 0.44f, len);

            var col = seg.GetComponent<BoxCollider>();
            if (col != null)
            {
                col.isTrigger = false;
                if (physMat != null) col.sharedMaterial = physMat;
            }
            if (mat != null)
            {
                seg.GetComponent<Renderer>().sharedMaterial = mat;
            }
        }
        return parent;
    }

    private static void FixTrackcam(GameObject barreras)
    {
        // Find Trackcam even when it is INACTIVE in the Hierarchy!
        Camera cam = null;
        foreach (var c in Resources.FindObjectsOfTypeAll<Camera>())
        {
            if (c.gameObject.scene.IsValid() && c.gameObject.name.IndexOf("Trackcam", System.StringComparison.OrdinalIgnoreCase) >= 0)
            {
                cam = c;
                break;
            }
        }
        if (cam == null)
        {
            Debug.LogWarning("v5: Could not find Trackcam even among inactive scene cameras.");
            return;
        }

        var camObj = cam.gameObject;
        var col = barreras.GetComponent<Collider>();
        var rend = barreras.GetComponent<Renderer>();
        Bounds b = (col != null) ? col.bounds : (rend != null ? rend.bounds : new Bounds(Vector3.zero, new Vector3(18f, 1f, 11f)));

        float yaw = camObj.transform.eulerAngles.y;
        camObj.transform.rotation = Quaternion.Euler(90f, yaw, 0f);

        Vector3 right = camObj.transform.right;
        Vector3 up = camObj.transform.up;
        float halfW = Mathf.Abs(right.x) * b.extents.x + Mathf.Abs(right.z) * b.extents.z;
        float halfH = Mathf.Abs(up.x) * b.extents.x + Mathf.Abs(up.z) * b.extents.z;

        float aspect = (cam.aspect > 0.1f) ? cam.aspect : (16f / 9f);
        if (cam.orthographic)
        {
            cam.orthographicSize = Mathf.Max(halfH, halfW / aspect) * 1.45f;
            camObj.transform.position = new Vector3(b.center.x, b.center.y + 18f, b.center.z);
        }
        else
        {
            float vFovRad = cam.fieldOfView * Mathf.Deg2Rad;
            float hFovRad = 2f * Mathf.Atan(Mathf.Tan(vFovRad * 0.5f) * aspect);
            float distH = halfH / Mathf.Tan(vFovRad * 0.5f);
            float distW = halfW / Mathf.Tan(hFovRad * 0.5f);
            float height = Mathf.Max(distH, distW) * 1.45f;
            camObj.transform.position = new Vector3(b.center.x, b.center.y + height, b.center.z);
        }

        Debug.Log("v5: Adjusted Trackcam (" + camObj.name + ", active=" + camObj.activeInHierarchy + ") to pos=" + camObj.transform.position + " ortho=" + cam.orthographic + " size=" + cam.orthographicSize);
    }

    [MenuItem("AutoDRIVE/Build Current Scene (Windows)")]
    public static void BuildCurrentWindows()
    {
        string scenePath = SaveCurrentScene();
        BuildForTarget(BuildTarget.StandaloneWindows64, "E:/AutoDRIVE_Track3_Windows/AutoDRIVE Simulator.exe", scenePath);
    }

    [MenuItem("AutoDRIVE/Build Current Scene (Linux)")]
    public static void BuildCurrentLinux()
    {
        string scenePath = SaveCurrentScene();
        BuildForTarget(BuildTarget.StandaloneLinux64, "E:/AutoDRIVE_Track3_Linux/AutoDRIVE Simulator.x86_64", scenePath);
    }

    private static string SaveCurrentScene()
    {
        var active = EditorSceneManager.GetActiveScene();
        string path = string.IsNullOrEmpty(active.path) ? DstScene : active.path;
        EditorSceneManager.SaveScene(active, path);
        AssetDatabase.Refresh();
        return path;
    }

    [MenuItem("AutoDRIVE/Build Track3 Scene & Windows")]
    public static void BuildWindows()
    {
        SetupScene();
        BuildForTarget(BuildTarget.StandaloneWindows64, "E:/AutoDRIVE_Track3_Windows/AutoDRIVE Simulator.exe", DstScene);
    }

    [MenuItem("AutoDRIVE/Build Track3 Scene & Linux")]
    public static void Run()
    {
        SetupScene();
        BuildForTarget(BuildTarget.StandaloneLinux64, "E:/AutoDRIVE_Track3_Linux/AutoDRIVE Simulator.x86_64", DstScene);
    }

    private static void SetupScene()
    {
        Debug.Log("BuildTrack3Scene v3 starting...");
        if (!File.Exists(SrcScene))
        {
            Debug.LogError("Source scene not found: " + SrcScene);
            return;
        }

        // Open existing F1TENTH scene directly, then Save As F1TENTH_Track3.unity
        var scene = EditorSceneManager.OpenScene(SrcScene, OpenSceneMode.Single);

        var infra = GameObject.Find("Infrastructure");
        if (infra != null)
        {
            // Destroy Infrastructure so missing prefabs like 'Berlin Track' inside it are completely removed
            Object.DestroyImmediate(infra);
        }

        var oldTrack = GameObject.Find("Track3_F1Tenth");
        if (oldTrack != null)
        {
            Object.DestroyImmediate(oldTrack);
        }

        var fbxPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(FbxPath);
        if (fbxPrefab == null)
        {
            Debug.LogError("FBX asset not found: " + FbxPath);
            return;
        }

        var trackObj = (GameObject)PrefabUtility.InstantiatePrefab(fbxPrefab);
        trackObj.name = "Track3_F1Tenth";
        trackObj.transform.position = Vector3.zero;
        trackObj.transform.rotation = Quaternion.identity;

        foreach (var t in trackObj.GetComponentsInChildren<Transform>(true))
        {
            if (t.name.Contains("Barreras_Collider"))
            {
                t.gameObject.layer = 0;
                var mf = t.GetComponent<MeshFilter>();
                var mc = t.GetComponent<MeshCollider>();
                if (mc == null)
                {
                    mc = t.gameObject.AddComponent<MeshCollider>();
                }
                if (mf != null && mf.sharedMesh != null)
                {
                    mc.sharedMesh = mf.sharedMesh;
                }
                var mr = t.GetComponent<MeshRenderer>();
                if (mr != null)
                {
                    mr.enabled = false;
                }
            }
        }

        var car = GameObject.Find("F1TENTH");
        if (car != null)
        {
            car.transform.position = new Vector3(-7.65f, 0.08f, -0.75f);
            car.transform.rotation = Quaternion.identity;
        }

        EditorSceneManager.SaveScene(scene, DstScene);
        AssetDatabase.Refresh();
    }

    private static void BuildForTarget(BuildTarget target, string outPath, string scenePath)
    {
        PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.Mono2x);
        Directory.CreateDirectory(Path.GetDirectoryName(outPath));
        var buildOpts = new BuildPlayerOptions
        {
            scenes = new[] { scenePath },
            locationPathName = outPath,
            target = target,
            options = BuildOptions.None
        };

        var report = BuildPipeline.BuildPlayer(buildOpts);
        Debug.Log("BuildTrack3Scene (" + target + ") result: " + report.summary.result + " (" + report.summary.totalErrors + " errors)");
    }
}
