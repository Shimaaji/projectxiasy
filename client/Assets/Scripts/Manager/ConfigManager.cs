using cfg;
using Luban.SimpleJSON;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

public class ConfigManager : Singleton<ConfigManager>
{
    public Tables Tables;
    public void Init()
    {
        Debug.Log("配置加载初始化");
        Tables = new cfg.Tables(ConfigLoader);
    }

    public JSONNode ConfigLoader(string jsonFileName)
    {
        return JSON.Parse(File.ReadAllText($"{PathUtil.ConfigPath}{jsonFileName}.json"));
    }
}
