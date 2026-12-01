// UIControllerSceneAudit: đếm UIController trong scene asset Init/Menu/Game mà không cần vào Play Mode.
// Đặt trong một thư mục Editor của title. Menu: Tools/Clone Unity Game/Audit UIController.
// Chạy batch: Unity -batchmode -quit -projectPath . -executeMethod ProjectFiles.EditorTools.UIControllerSceneAudit.RunBatch
//
// Kỳ vọng mặc định (UIController ở Menu): Init 0, Menu 1, Game 0. Nếu dự án đặt UIController ở scene khác,
// sửa Expected bên dưới và ghi lựa chọn vào manifest (overrides.uiControllerScene).
// Tên type lấy theo framework; đổi ControllerTypeName nếu phiên bản framework dùng tên khác.

using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ProjectFiles.EditorTools
{
    public static class UIControllerSceneAudit
    {
        const string ControllerTypeName = "UIController";

        static readonly Dictionary<string, int> Expected = new Dictionary<string, int>
        {
            { "Init", 0 },
            { "Menu", 1 },
            { "Game", 0 },
        };

        [MenuItem("Tools/Clone Unity Game/Audit UIController")]
        public static void RunFromMenu()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var ok = Audit(out var report);
            Debug.Log(report);
            EditorUtility.DisplayDialog("UIController audit", ok ? "Đạt" : "Sai lệch, xem Console", "OK");
        }

        public static void RunBatch()
        {
            var ok = Audit(out var report);
            Debug.Log(report);
            EditorApplication.Exit(ok ? 0 : 1);
        }

        static bool Audit(out string report)
        {
            var type = FindType(ControllerTypeName);
            if (type == null)
            {
                report = $"[UIControllerSceneAudit] Không tìm thấy type '{ControllerTypeName}'. Sửa ControllerTypeName theo framework.";
                return false;
            }

            var lines = new List<string> { $"[UIControllerSceneAudit] type={type.FullName}" };
            var ok = true;
            var setup = EditorSceneManager.GetSceneManagerSetup();
            try
            {
                foreach (var pair in Expected)
                {
                    var path = FindScenePath(pair.Key);
                    if (path == null)
                    {
                        lines.Add($"  {pair.Key}: KHÔNG tìm thấy scene");
                        ok = false;
                        continue;
                    }

                    var scene = EditorSceneManager.OpenScene(path, OpenSceneMode.Additive);
                    // includeInactive: object inactive vẫn bị tính, vì nó có thể được bật lúc chạy.
                    var found = scene.GetRootGameObjects()
                        .SelectMany(root => root.GetComponentsInChildren(type, true))
                        .Select(c => HierarchyPath(((Component)c).transform))
                        .ToList();
                    var pass = found.Count == pair.Value;
                    ok &= pass;
                    lines.Add($"  {pair.Key} ({path}): {found.Count}/{pair.Value} {(pass ? "đạt" : "SAI LỆCH")}");
                    lines.AddRange(found.Select(p => $"    - {p}"));
                    EditorSceneManager.CloseScene(scene, true);
                }
            }
            finally
            {
                // Scene chưa lưu (batch mode) không có path, không khôi phục được.
                if (setup.Length > 0 && setup.All(s => !string.IsNullOrEmpty(s.path)))
                    EditorSceneManager.RestoreSceneManagerSetup(setup);
            }

            report = string.Join("\n", lines);
            return ok;
        }

        static Type FindType(string name) =>
            TypeCache.GetTypesDerivedFrom<MonoBehaviour>().FirstOrDefault(t => t.Name == name);

        static string FindScenePath(string sceneName)
        {
            // Ưu tiên scene trong Build Settings, rồi mới tìm trong toàn bộ Assets.
            var fromBuild = EditorBuildSettings.scenes
                .Select(s => s.path)
                .FirstOrDefault(p => System.IO.Path.GetFileNameWithoutExtension(p) == sceneName);
            if (fromBuild != null) return fromBuild;
            return AssetDatabase.FindAssets($"t:Scene {sceneName}")
                .Select(AssetDatabase.GUIDToAssetPath)
                .FirstOrDefault(p => System.IO.Path.GetFileNameWithoutExtension(p) == sceneName);
        }

        static string HierarchyPath(Transform t)
        {
            var parts = new Stack<string>();
            for (; t != null; t = t.parent) parts.Push(t.name);
            return string.Join("/", parts);
        }
    }
}
