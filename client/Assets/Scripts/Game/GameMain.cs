using cfg;
using UnityEngine;

public class GameMain : MonoBehaviour
{
    void Start()
    {
        LoadConfig();

        Unit unit = ConfigManager.Instance.Tables.TbUnit.Get(1);
        string path = ResUtil.PlayerModelPath + unit.Model;
        ResourceManager.Instance.LoadAsync<GameObject>(path, TestFun);
        Debug.Log(ResourceManager.Instance.GetRefCount<GameObject>(path));

        ResourceManager.Instance.LoadAsync<GameObject>(path, TestFun);
        Debug.Log(ResourceManager.Instance.GetRefCount<GameObject>(path));

        ResourceManager.Instance.UnLoadAsset<GameObject>(path, false, TestFun);
        Debug.Log(ResourceManager.Instance.GetRefCount<GameObject>(path));

        ResourceManager.Instance.UnLoadAsset<GameObject>(path, false, TestFun);
        Debug.Log(ResourceManager.Instance.GetRefCount<GameObject>(path));

        //Instantiate(ResourceManager.Instance.Load<GameObject>(path));
        //Debug.Log(ResourceManager.Instance.GetRefCount<GameObject>(path));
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
