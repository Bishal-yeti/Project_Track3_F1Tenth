using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class BuildTrack3Scene
{
    private const string SrcScene = "Assets/Scenes/F1TENTH.unity";
    private const string DstScene = "Assets/Scenes/F1TENTH_Track3.unity";
    private const string FbxPath = "Assets/Track3_F1Tenth/Track3_F1Tenth.fbx";

    [MenuItem("AutoDRIVE/Build Track3 Scene & Windows")]
    public static void BuildWindows()
    {
        SetupScene();
        BuildForTarget(BuildTarget.StandaloneWindows64, "E:/AutoDRIVE_Track3_Windows/AutoDRIVE Simulator.exe");
    }

    [MenuItem("AutoDRIVE/Build Track3 Scene & Linux")]
    public static void Run()
    {
        SetupScene();
        BuildForTarget(BuildTarget.StandaloneLinux64, "E:/AutoDRIVE_Track3_Linux/AutoDRIVE Simulator.x86_64");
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

    private static void BuildForTarget(BuildTarget target, string outPath)
    {
        PlayerSettings.SetScriptingBackend(BuildTargetGroup.Standalone, ScriptingImplementation.Mono2x);
        Directory.CreateDirectory(Path.GetDirectoryName(outPath));
        var buildOpts = new BuildPlayerOptions
        {
            scenes = new[] { DstScene },
            locationPathName = outPath,
            target = target,
            options = BuildOptions.None
        };

        var report = BuildPipeline.BuildPlayer(buildOpts);
        Debug.Log("BuildTrack3Scene (" + target + ") result: " + report.summary.result + " (" + report.summary.totalErrors + " errors)");
    }
}
