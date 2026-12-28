using cfg;
using UnityEngine;

public class GameMain : MonoBehaviour
{
    void Start()
    {
        LoadConfig();

        Unit unit = ConfigManager.Instance.Tables.TbUnit.Get(1);
        string path = ResUtil.PlayerModelPath + unit.Model;
        Instantiate(EditorResManager.Instance.LoadEditorRes<GameObject>(path));
    }

    private void LoadConfig()
    {
        ConfigManager.Instance.Init();
    }
    private void TestFun(GameObject go)
    {
        Instantiate(go);
    }
}
