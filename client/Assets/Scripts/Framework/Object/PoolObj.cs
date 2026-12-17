using UnityEngine;

/// <summary>
/// 挂载在需要使用缓存对象池的Prefab上，用来处理缓存上限
/// </summary>
public class PoolObj : MonoBehaviour
{
    //默认10个
    public int maxCount = 10;
}
