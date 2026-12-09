using cfg;
using System;
using UnityEngine;

public class GameMain : MonoBehaviour
{
    void Start()
    {
        LoadConfig();
        GameObjectManager.Instance.CreatePlayer(1, (go)=>
        {
            Debug.Log("异步加载玩家模型完成");
            go.transform.position = Vector3.zero;
            go.transform.rotation = Quaternion.identity;
        });

        GameObjectManager.Instance.CreatePlayer(2, (go) =>
        {
            Debug.Log("同步加载玩家模型完成");
            go.transform.position = new Vector3Int(3, 0, 0);
            go.transform.rotation = Quaternion.identity;
        }, false);
    }

    private void LoadConfig()
    {
        ConfigManager.Instance.Init();
    }
}
