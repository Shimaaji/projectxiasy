using Luban.SimpleJSON;
using System.IO;
using UnityEngine;

public class ResourceManager : Singleton<ResourceManager>
{
    public void Init()
    {
        Debug.Log("资源加载初始化");
    }
}
