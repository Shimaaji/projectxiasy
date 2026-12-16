using Mono.Cecil;
using System.Collections.Generic;
using UnityEngine;

public class PoolManager : Singleton<PoolManager>
{
    private Dictionary<string, Stack<GameObject>> poolDic = new();

    public GameObject GetObj(string name)
    {
        GameObject go;
        if (poolDic.ContainsKey(name) && poolDic[name].Count > 0)
        {
            go = poolDic[name].Pop();
            go.SetActive(true);
        }
        else
        {
            go = GameObject.Instantiate(Resources.Load<GameObject>(name));
            poolDic[name] = new();
            poolDic[name].Push(go);
        }
        return go;
    }

    public void PushObj(string name, GameObject go)
    {
        go.SetActive(false);
        if (!poolDic.ContainsKey(name))
            poolDic.Add(name, new());

        poolDic[name].Push(go);
    }

    public void ClearPool()
    {
        poolDic.Clear();
    }
}
