using Luban.SimpleJSON;
using Mono.Cecil;
using System;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using static UnityEngine.AdaptivePerformance.Provider.AdaptivePerformanceSubsystemDescriptor;

public class ResourceManager : Singleton<ResourceManager>
{
    public void Init()
    {
        Debug.Log("资源加载初始化");
    }

    public GameObject LoadResource(string path)
    {
        GameObject go = null;
        UnityEngine.Object prefab = Resources.Load(path);
        if (prefab != null)
        {
            go = (GameObject)GameObject.Instantiate(prefab);
        }

        return go;
    }

    public void LoadResourceAsync(string path, Action<GameObject> callback = null)
    {
        ResourceRequest request = Resources.LoadAsync<GameObject>(path);
        request.completed += _ =>
        {
            GameObject go = null;
            if (request.asset != null)
            {
                go = GameObject.Instantiate(request.asset) as GameObject;
            }
            else
            {
                Debug.LogError($"异步加载资源失败: {path}");
            }

            callback?.Invoke(go);
        };
    }
}
