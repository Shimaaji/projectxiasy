using cfg;
using System;
using UnityEngine;

public class GameMain : MonoBehaviour
{
    void Start()
    {
        LoadConfig();
        GameObjectManager.Instance.CreatePlayer(1);
    }

    private void LoadConfig()
    {
        ConfigManager.Instance.Init();
    }
}
